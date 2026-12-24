"""Mine verified tasks from a repository's own git history.

The blocker DarwinX names for deployment is that "fitness needs a verifier and
production tasks rarely arrive with one". A repo's history is a free supply:
every commit that changed source code *and* tests is a task —

    start from the parent commit, bring in the commit's tests,
    ask the agent to make them pass (the commit message is the issue text),
    verify by running exactly those tests.

These tasks are specific to the team's codebase, conventions and tooling, which
is the distribution their agent actually works on.
"""

from __future__ import annotations

import fnmatch
import subprocess
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from .tasks import Task, TaskSuite

DEFAULT_TEST_GLOBS = ("test_*.py", "*_test.py", "tests/*", "test/*", "*.test.*", "*.spec.*", "__tests__/*", "*Test.java", "*_test.go")


def _git(repo: str | Path, *args: str) -> str:
    proc = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout


def is_test_file(path: str, globs: tuple[str, ...] = DEFAULT_TEST_GLOBS) -> bool:
    p = PurePosixPath(path)
    parts = p.parts
    for g in globs:
        if fnmatch.fnmatch(p.name, g):
            return True
        if "/" in g:  # directory pattern like tests/*
            d = g.split("/")[0]
            if d in parts[:-1]:
                return True
    return False


@dataclass
class MineConfig:
    test_cmd: str = "{python} -m pytest -q {tests}"
    max_commits: int = 300
    max_tasks: int = 60
    heldout_fraction: float = 0.3
    test_globs: tuple[str, ...] = DEFAULT_TEST_GLOBS
    max_files_changed: int = 15
    since: str | None = None  # only commits after this date (e.g. "2026-07-01"): newer than the model's training data


def mine_git_tasks(repo: str | Path, cfg: MineConfig | None = None) -> TaskSuite:
    cfg = cfg or MineConfig()
    repo = Path(repo).resolve()
    since = [f"--since={cfg.since}"] if cfg.since else []
    log = _git(repo, "log", "--no-merges", f"-n{cfg.max_commits}", *since, "--format=%H%x1f%P%x1f%s%x1f%b%x1e")
    tasks: list[Task] = []
    for rec in log.split("\x1e"):
        rec = rec.strip("\n")
        if not rec.strip():
            continue
        sha, parents, subject, body = (rec.split("\x1f") + ["", "", "", ""])[:4]
        parents = parents.split()
        if len(parents) != 1:
            continue  # root commit (nothing to start from) or merge
        changes = _git(repo, "diff-tree", "--no-commit-id", "--name-status", "-r", sha).splitlines()
        added_or_modified, src = [], []
        for line in changes:
            bits = line.split("\t")
            if len(bits) < 2:
                continue
            status, path = bits[0], bits[-1]
            if is_test_file(path, cfg.test_globs):
                if status[0] in "AM":
                    added_or_modified.append(path)
            else:
                src.append(path)
        if not added_or_modified or not src or len(changes) > cfg.max_files_changed:
            continue
        tests = sorted(added_or_modified)
        test_cmd = cfg.test_cmd.replace("{tests}", " ".join(tests))  # not .format(): {python} must survive
        prompt = (
            f"{subject.strip()}\n\n{body.strip()}\n\n"
            f"Implement this change in the repository. These tests describe the expected behavior and must pass "
            f"(do not modify them): {', '.join(tests)}\n"
            f"Run them with: {test_cmd}"
        ).replace("\n\n\n", "\n\n")
        tasks.append(
            Task(
                id=f"git-{sha[:10]}",
                prompt=prompt,
                verifier={"type": "command", "cmd": test_cmd},
                tags=["git"],
                meta={"repo": str(repo), "base": parents[0], "commit": sha, "test_files": tests, "src_files": sorted(src)},
            )
        )
        if len(tasks) >= cfg.max_tasks:
            break
    return TaskSuite(tasks).assign_splits(cfg.heldout_fraction)


@dataclass
class Validation:
    task_id: str
    ok: bool
    fails_before: bool
    passes_after: bool
    seconds: float
    note: str = ""


def validate_task(task: Task, max_seconds: float = 120.0, repeats: int = 3) -> Validation:
    """SWE-bench-style fail-to-pass check: the task's tests must FAIL on the base snapshot
    (with the new tests written in) and PASS on the fixing commit, every one of `repeats` times.
    The repeats catch flaky tests: a more-itertools test with a random zero denominator failed ~40% of runs
    whatever the code did, and a single lucky pass had let it into the task pool."""
    import shutil
    import tempfile
    import time

    from .targets.command import materialize
    from .tasks import verify

    meta = task.meta
    tmp = Path(tempfile.mkdtemp(prefix="lamarck-validate-"))
    runs_after = 0
    try:
        before = materialize(meta["repo"], meta["base"], tmp / "before", meta["commit"], meta.get("test_files", []))
        fails_before = not verify(task, "", workdir=before, timeout=int(max_seconds) + 30).passed
        after = materialize(meta["repo"], meta["commit"], tmp / "after")
        t0 = time.monotonic()
        passes_after = verify(task, "", workdir=after, timeout=int(max_seconds) + 30).passed
        secs = time.monotonic() - t0
        runs_after = 1
        while passes_after and runs_after < repeats:
            passes_after = verify(task, "", workdir=after, timeout=int(max_seconds) + 30).passed
            runs_after += 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    note = ""
    if not passes_after and runs_after > 1:
        note = f"flaky: tests passed with the real fix, then failed on run {runs_after} of {repeats}"
    elif not passes_after:
        note = "tests do not pass even with the real fix (environment or dependencies?)"
    elif not fails_before:
        note = "tests already pass before the fix (nothing to do)"
    elif secs > max_seconds:
        note = f"tests too slow ({secs:.0f}s > {max_seconds:.0f}s)"
    return Validation(task.id, fails_before and passes_after and secs <= max_seconds, fails_before, passes_after, secs, note)


def validate_suite(suite: TaskSuite, max_seconds: float = 120.0, log=print, repeats: int = 3) -> tuple[TaskSuite, list[Validation]]:
    results = []
    for t in suite.tasks:
        v = validate_task(t, max_seconds, repeats)
        results.append(v)
        if log:
            log(f"  {'OK  ' if v.ok else 'DROP'} {t.id} ({v.seconds:.1f}s) {v.note}")
    keep = {v.task_id for v in results if v.ok}
    return TaskSuite([t for t in suite.tasks if t.id in keep]), results


HIDDEN_SUFFIX = "-h"
NAMED_SUFFIX = "-n"


def _test_functions(source: str) -> dict[str, str]:
    """Test functions in a Python test file, by pytest-style name ("test_x" or "TestC::test_x"), with a dump of
    their syntax tree (comparing those ignores formatting and is fast on test files thousands of lines long)."""
    import ast

    try:
        tree = ast.parse(source)
    except SyntaxError:
        return {}
    found: dict[str, str] = {}

    def walk(body, prefix: str) -> None:
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
                found[prefix + node.name] = ast.dump(node)
            elif isinstance(node, ast.ClassDef):  # pytest also collects unittest.TestCase classes of any name
                walk(node.body, f"{prefix}{node.name}::")

    walk(tree.body, "")
    return found


def changed_test_names(repo: str | Path, base: str, commit: str, test_files: list[str]) -> list[str]:
    """Names of the tests a commit adds or changes ("path::name"): the ones its fix has to make pass.
    Only Python test files are read; a file the commit adds counts every test in it."""
    names = []
    for f in test_files:
        if not f.endswith(".py"):
            continue
        new = _test_functions(_git(repo, "show", f"{commit}:{f}"))
        try:
            old = _test_functions(_git(repo, "show", f"{base}:{f}"))
        except RuntimeError:
            old = {}
        names += [f"{f}::{n}" for n, src in new.items() if old.get(n) != src]
    return names


def hide_tests(suite: TaskSuite, names: bool = False) -> TaskSuite:
    """Harder versions of git-mined tasks: the agent gets only the change description, not the tests.

    With the tests shown, a strong agent solves almost every task ("make these failing tests pass" is mostly
    spelled out): Claude Code with Sonnet 5.5 solved 79 of 80 attempts on recent commits. Here the agent sees
    the commit message and may run and add its own tests; the real tests are written in only after it
    finishes (see CommandTarget) and decide the result. The fail-before / pass-after check doesn't depend on
    what the agent is shown, so validated tasks stay valid.

    Converted tasks get new ids (suffix "-h"): saved attempts are keyed by task id, so reusing the old ids
    would silently replay attempts made with the tests shown.

    Expect some tasks to become impossible rather than hard: hidden tests may check exact names a commit
    message never mentions. Calibration sets those aside (solved on no attempt).

    names=True is a middle step: the test code stays hidden, but the prompt lists the names of the tests the
    commit adds or changes. With the tests fully hidden, most failed attempts missed a detail the description
    never states (a class name, an exact error message, exact SQL); test names sometimes carry those hints.
    Such tasks get the suffix "-n" instead of "-h"."""
    out = []
    for t in suite.tasks:
        if t.meta.get("hidden_tests"):
            out.append(t)
            continue
        meta = t.meta
        for key in ("repo", "commit", "test_files"):
            if key not in meta:
                raise ValueError(f"task {t.id} lacks meta[{key!r}]: only git-mined tasks can hide their tests")
        message = _git(meta["repo"], "log", "-1", "--format=%s%n%n%b", meta["commit"]).strip()
        run_cmd = str(t.verifier.get("cmd", ""))
        for f in meta["test_files"]:
            run_cmd = run_cmd.replace(f" {f}", "")
        prompt = (f"{message}\n\nImplement this change in the repository. After you finish, hidden tests will check it. "
                  f"You may run the existing tests and add your own.\n"
                  + (f"The test suite runs with: {run_cmd}\n" if run_cmd else ""))
        tag, suffix, extra = "hidden-tests", HIDDEN_SUFFIX, {}
        if names:
            listed = changed_test_names(meta["repo"], meta["base"], meta["commit"], meta["test_files"])
            if listed:
                more = f"- ...and {len(listed) - 40} more\n" if len(listed) > 40 else ""
                prompt += ("The hidden tests that must pass (names only; their code is not shown):\n"
                           + "".join(f"- {n}\n" for n in listed[:40]) + more)
            else:  # the commit changed test data or fixtures, not single test functions
                prompt += "The hidden tests are in: " + ", ".join(meta["test_files"]) + " (their code is not shown)\n"
            tag, suffix, extra = "named-tests", NAMED_SUFFIX, {"shown_test_names": listed}
        out.append(Task(f"{t.id}{suffix}", prompt, dict(t.verifier), t.split, [*t.tags, tag],
                        {**meta, "hidden_tests": True, "shown_tests_id": t.id, **extra}))
    return TaskSuite(out)
