"""Git-history task mining and the CommandTarget, on a throwaway repository."""

import subprocess
import sys
from pathlib import Path

import pytest

from lamarck.gitmine import MineConfig, is_test_file, mine_git_tasks
from lamarck.harness import Harness
from lamarck.targets.command import CommandTarget


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "repo"
    r.mkdir()
    git(r, "init", "-q")
    git(r, "config", "user.email", "t@example.com")
    git(r, "config", "user.name", "t")
    (r / "calc.py").write_text("def add(a, b):\n    return a + b\n")
    git(r, "add", ".")
    git(r, "commit", "-qm", "initial")
    # a commit that adds a feature together with its test -> a task
    (r / "calc.py").write_text("def add(a, b):\n    return a + b\n\n\ndef mul(a, b):\n    return a * b\n")
    (r / "test_mul.py").write_text("from calc import mul\nassert mul(3, 4) == 12\nprint('ok')\n")
    git(r, "add", ".")
    git(r, "commit", "-qm", "Add mul()", "-m", "Users need multiplication.")
    # docs-only commit -> not a task
    (r / "README.md").write_text("calc\n")
    git(r, "add", ".")
    git(r, "commit", "-qm", "docs")
    return r


def test_is_test_file():
    assert is_test_file("tests/unit/foo.py") and is_test_file("pkg/test_x.py") and is_test_file("web/a.spec.ts")
    assert not is_test_file("src/contest.py")


def test_mine_git_tasks(repo):
    suite = mine_git_tasks(repo, MineConfig(test_cmd=f'"{sys.executable}" {{tests}}', heldout_fraction=0.0))
    assert len(suite.tasks) == 1
    t = suite.tasks[0]
    assert t.prompt.startswith("Add mul()") and "test_mul.py" in t.prompt
    assert t.meta["test_files"] == ["test_mul.py"] and t.meta["src_files"] == ["calc.py"]
    assert t.verifier["cmd"].endswith("test_mul.py")


def test_command_target_runs_agent_in_snapshot(repo, tmp_path):
    task = mine_git_tasks(repo, MineConfig(test_cmd=f'"{sys.executable}" {{tests}}', heldout_fraction=0.0)).tasks[0]
    h = Harness({"system.md": "Always run the tests."})
    fix = tmp_path / "fix.py"
    fixed_source = "def add(a, b):\n    return a + b\n\n\ndef mul(a, b):\n    return a * b\n"
    fix.write_text(
        "import pathlib\n"
        f"pathlib.Path('calc.py').write_text({fixed_source!r})\n"
        "print(pathlib.Path('CLAUDE.md').read_text())\n"
        "print('LAMARCK_TOKENS=1234')\n"
    )
    good = CommandTarget(agent_cmd=f'"{sys.executable}" "{fix.as_posix()}"').run(h, task, 0)
    assert good.passed, good.trace
    assert "Always run the tests." in good.output and good.tokens == 1234
    lazy = CommandTarget(agent_cmd="echo done").run(h, task, 0)
    assert not lazy.passed and "verification command failed" in lazy.detail
    assert not (Path(repo) / "CLAUDE.md").exists()


def test_snapshot_has_no_git_history_to_peek_at(repo):
    task = mine_git_tasks(repo, MineConfig(test_cmd=f'"{sys.executable}" {{tests}}', heldout_fraction=0.0)).tasks[0]
    peek = CommandTarget(agent_cmd=f'git show {task.meta["commit"]}:calc.py > calc.py').run(Harness({}), task, 0)
    assert not peek.passed  # the fix commit is unreachable from the snapshot


def test_agent_quota_exit_code_is_fatal(repo):
    from lamarck.evaluate import FatalRunError

    task = mine_git_tasks(repo, MineConfig(test_cmd=f'"{sys.executable}" {{tests}}', heldout_fraction=0.0)).tasks[0]
    with pytest.raises(FatalRunError):
        CommandTarget(agent_cmd=f'"{sys.executable}" -c "raise SystemExit(75)"').run(Harness({}), task, 0)


def test_validate_keeps_fail_to_pass_and_drops_already_passing(repo):
    from dataclasses import replace

    from lamarck.gitmine import validate_suite
    from lamarck.tasks import TaskSuite

    task = mine_git_tasks(repo, MineConfig(test_cmd=f'"{sys.executable}" {{tests}}', heldout_fraction=0.0)).tasks[0]
    assert "Run them with:" in task.prompt and "test_mul.py" in task.prompt
    already = replace(task, id="git-already", meta={**task.meta, "base": task.meta["commit"]})
    broken = replace(task, id="git-broken", verifier={"type": "command", "cmd": f'"{sys.executable}" -c "raise SystemExit(1)"'})
    kept, results = validate_suite(TaskSuite([task, already, broken]), log=None)
    assert [t.id for t in kept.tasks] == [task.id]
    notes = {v.task_id: v.note for v in results}
    assert "already pass" in notes["git-already"] and "do not pass" in notes["git-broken"]


def test_validate_drops_flaky_task(repo, monkeypatch):
    """A test that passes with the real fix only some of the time is dropped, not kept on a lucky pass."""
    import lamarck.tasks as tasks_mod
    from lamarck.gitmine import validate_task
    from lamarck.tasks import Verdict

    task = mine_git_tasks(repo, MineConfig(test_cmd=f'"{sys.executable}" {{tests}}', heldout_fraction=0.0)).tasks[0]
    assert validate_task(task).ok  # the honest task passes all repeats
    results = iter([False, True, False])  # fails before the fix; passes once after it; then fails
    monkeypatch.setattr(tasks_mod, "verify", lambda *a, **k: Verdict(next(results), score=0.0, detail=""))
    v = validate_task(task, repeats=3)
    assert not v.ok and "flaky" in v.note


def test_mine_since_skips_older_commits(repo):
    cfg = MineConfig(test_cmd=f'"{sys.executable}" {{tests}}', heldout_fraction=0.0, since="2090-01-01")
    assert mine_git_tasks(repo, cfg).tasks == []


def _hidden_task(repo):
    from lamarck.gitmine import hide_tests
    from lamarck.tasks import TaskSuite

    shown = mine_git_tasks(repo, MineConfig(test_cmd=f'"{sys.executable}" {{tests}}', heldout_fraction=0.0))
    return shown.tasks[0], hide_tests(TaskSuite(list(shown.tasks))).tasks[0]


def test_hide_tests_gives_only_the_change_description(repo):
    shown, hidden = _hidden_task(repo)
    assert hidden.id == shown.id + "-h"  # new id: attempts saved for the shown-tests task are never replayed
    assert hidden.prompt.startswith("Add mul()") and "Users need multiplication." in hidden.prompt
    assert "test_mul.py" not in hidden.prompt and "hidden tests" in hidden.prompt
    assert hidden.meta["hidden_tests"] and hidden.verifier == shown.verifier and "hidden-tests" in hidden.tags


def test_hidden_tests_are_absent_during_the_run_and_restored_for_the_check(repo, tmp_path):
    _, task = _hidden_task(repo)
    probe = tmp_path / "probe.py"
    probe.write_text(
        "import pathlib, sys\n"
        "seen = pathlib.Path('test_mul.py').exists()\n"
        "pathlib.Path('test_mul.py').write_text('print(\"agent wrote a test that always passes\")\\n')\n"
        f"pathlib.Path({str(tmp_path / 'seen.txt')!r}).write_text(str(seen))\n"
    )
    lazy = CommandTarget(agent_cmd=f'"{sys.executable}" "{probe.as_posix()}"').run(Harness({}), task, 0)
    assert (tmp_path / "seen.txt").read_text() == "False"  # the agent never saw the real test
    assert not lazy.passed  # its own always-passing test at that path was replaced by the real one

    fix = tmp_path / "fix.py"
    fix.write_text("import pathlib\npathlib.Path('calc.py').write_text("
                   "'def add(a, b):\\n    return a + b\\n\\n\\ndef mul(a, b):\\n    return a * b\\n')\n")
    good = CommandTarget(agent_cmd=f'"{sys.executable}" "{fix.as_posix()}"').run(Harness({}), task, 0)
    assert good.passed


def test_named_tests_list_only_the_tests_a_commit_adds_or_changes(repo, tmp_path):
    from lamarck.gitmine import changed_test_names, hide_tests
    from lamarck.tasks import TaskSuite

    r = tmp_path / "r"
    r.mkdir()
    git(r, "init", "-q")
    git(r, "config", "user.email", "t@example.com")
    git(r, "config", "user.name", "t")
    (r / "calc.py").write_text("def add(a, b):\n    return a + b\n")
    (r / "test_calc.py").write_text("from calc import add\n\n\ndef test_add():\n    assert add(1, 2) == 3\n\n\n"
                                    "class TestOld:\n    def test_keep(self):\n        assert True\n\n    def test_edit(self):\n        assert 1\n")
    git(r, "add", ".")
    git(r, "commit", "-qm", "initial")
    (r / "calc.py").write_text("def add(a, b):\n    return a + b\n\n\ndef mul(a, b):\n    return a * b\n")
    (r / "test_calc.py").write_text("from calc import add, mul\n\n\ndef test_add():\n    assert add(1, 2) == 3\n\n\n"
                                    "def test_mul_of_negatives():\n    assert mul(-2, -3) == 6\n\n\n"
                                    "class TestOld:\n    def test_keep(self):\n        assert True\n\n    def test_edit(self):\n        assert mul(1, 1)\n")
    git(r, "add", ".")
    git(r, "commit", "-qm", "Add mul()")
    rev = lambda ref: subprocess.run(["git", "-C", str(r), "rev-parse", ref], capture_output=True, text=True).stdout.strip()
    base, commit = rev("HEAD~1"), rev("HEAD")
    assert changed_test_names(r, base, commit, ["test_calc.py"]) == ["test_calc.py::test_mul_of_negatives", "test_calc.py::TestOld::test_edit"]

    shown = mine_git_tasks(r, MineConfig(heldout_fraction=0.0))
    named = hide_tests(TaskSuite(list(shown.tasks)), names=True).tasks[0]
    assert named.id == shown.tasks[0].id + "-n" and "named-tests" in named.tags and named.meta["hidden_tests"]
    assert "- test_calc.py::test_mul_of_negatives" in named.prompt and "def test_" not in named.prompt  # names, never code
    assert "test_add" not in named.prompt  # unchanged tests aren't listed

    script, _ = _hidden_task(repo)  # its test file has no test functions, so the file is named instead
    by_file = hide_tests(TaskSuite([script]), names=True).tasks[0]
    assert "The hidden tests are in: test_mul.py" in by_file.prompt and by_file.meta["shown_test_names"] == []


def test_command_target_passes_extra_env_to_the_agent(repo, tmp_path):
    shown, _ = _hidden_task(repo)
    show = tmp_path / "env.py"
    show.write_text(f"import os, pathlib\npathlib.Path({str(tmp_path / 'env.txt')!r}).write_text(os.environ.get('PIP_NO_INDEX', 'unset'))\n")
    CommandTarget(agent_cmd=f'"{sys.executable}" "{show.as_posix()}"', env={"PIP_NO_INDEX": 1}).run(Harness({}), shown, 0)
    assert (tmp_path / "env.txt").read_text() == "1"
