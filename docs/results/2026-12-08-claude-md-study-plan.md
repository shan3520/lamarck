# Pre-registered plan: do popular CLAUDE.md tips help Claude Code?

*Registered 2026-12-08, before any run of this study. Results are published whatever they show.*

## Question
Five popular `CLAUDE.md` tips: does adding one to a plain instruction file make Claude Code solve more real coding tasks, fewer, or no measurably different number? Three are tips Anthropic's own [Claude Code best practices](https://code.claude.com/docs/en/best-practices) list under "what you can stop doing". Two are practices it recommends.

## Variants
Each variant is the baseline plus one line, in `examples/claude-md-study/variants/<name>/system.md`.

| Variant | Added line (verbatim) | Source |
|---|---|---|
| `baseline` | *(none)*: "You are a software engineer working in this repository. Implement the requested change." | n/a |
| `think-hard` | "Think hard before you act." | Best practices → What you can stop doing: "`think hard`, `think harder`, `be thorough` in the prompt" |
| `keep-going` | "Keep going until the task is fully done. Don't be lazy." | Best practices → What you can stop doing: "Tell Claude to keep going, loop until done, don't be lazy" |
| `caps-minimal` | "IMPORTANT: YOU MUST keep your changes minimal and focused." | Best practices → What you can stop doing: "Add IMPORTANT or ALL CAPS to instructions Claude keeps missing" |
| `tests-until-pass` | "Run the tests after your change, and keep going until they pass." | Best practices, recommended: "run the auth tests after, and keep going until they pass" |
| `failing-test-first` | "First write a failing test that reproduces the problem, then fix it." | Best practices, recommended: "write a failing test that reproduces it, then fix it" |

**Known confound:** `caps-minimal` adds an instruction (minimal changes) as well as the emphasis style, so its result can't separate the two.

## Agent
Claude Code CLI with Claude Sonnet 5.5 (`--model sonnet`), in non-interactive mode:
- **Mode:** `claude -p --output-format json --permission-mode acceptEdits --allowedTools Bash PowerShell --strict-mcp-config --no-session-persistence`. The full spec is in `examples/claude-md-study/agents/claude-code-sonnet.json`.
- **Instructions:** the variant is written to `CLAUDE.md` in a fresh snapshot of the repository at the task's base commit, with no `.git` directory.
- **Account:** the author's Claude subscription. No global or parent-folder `CLAUDE.md` exists on the machine (checked 2026-12-08).
- **Model guard:** each attempt records which models answered. A comparison is INCONCLUSIVE if that set changes between attempts.

## Tasks
1. **Pool:** 40 tasks, chosen by SHA-256 of `"claude-study:" + task id` (no outcomes seen) from the 74 validated tasks in `examples/real-repo/tasks.pool.json`. They come from itsdangerous, python-slugify and more-itertools commits, and each one's tests fail before the real fix and pass after it. The list is in `examples/claude-md-study/tasks.calibration-pool.json`.
2. **Calibration:** run `baseline` on all 40, 2 attempts each, with seeds 20000 and up, which are never reused. A task is **learnable** if it passes exactly 1 of 2.
3. **Study set:**
   - If 16 or more tasks are learnable, use the 16 that come first by SHA-256 of `"study-set:" + task id`.
   - If 10–15 are learnable, use all of them.
   - If fewer than 10 are learnable, add the tasks that passed 2 of 2, in the same hash order, until there are 16. Disclosed in the results.

## Measurement
- **Attempts:** each variant runs 4 times per study task, with seeds 30000–30003. The baseline arm is run **once** and its saved attempts are shared by all five comparisons. It has the same instructions, agent, tasks and seeds in each, so the results are identical by construction.
- **Command:** one `lamarck compare` per tip, `--base variants/baseline --candidate variants/<tip>`, with `gate.noise_mult = 2.0`.

## Verdict rule, fixed now
- **BETTER / WORSE:** the candidate's mean score minus the baseline's exceeds **2 ×** the combined bootstrap noise band (in either direction). The factor of 2 instead of 1 is there because five comparisons are made at once.
- **NO CLEAR DIFFERENCE:** anything else.
- **INCONCLUSIVE:**
  - fewer than 20 attempts per variant;
  - more than 10% of either side's attempts failing for technical reasons (login, usage limits, outages);
  - or the answering model changing between attempts.
- **Reporting:** all five results are reported, each with its per-task table and its token-cost difference. The study may pause and resume over several days because of plan usage limits; saved attempts are never re-run.

## Calibration outcome (recorded 2026-12-08, before any study attempt at seeds 30000+)
- **Sonnet 5.5 in Claude Code solved 39 of the 40 pool tasks on both attempts.** By the rule above there are 0 learnable tasks, so the study set would be 16 tasks the baseline always solves. A study on that set can show a tip making Claude **worse**, but not better.
- **The 40th task (`git-6887a7bd5a`, more-itertools "Add running_median") has a broken test, not a hard problem.** The test builds `Fraction(randrange(-500, 500), randrange(1_000))`, so the denominator is sometimes 0 and the test fails at random whatever the code does. Claude pointed this out in both attempts. The task is treated as defective. It was also in Showcase 2, where it scored 0/4 on both sides, so that verdict is unchanged.
- Calibration used 80 attempts, all answered by `claude-sonnet-5-5`, with no technical failures, at about $9.60 API-equivalent (on a subscription it counts against plan limits instead).
- **No study attempt has been run.** Whether to run the set as registered or register a harder task set is decided and recorded here before any attempt at seeds 30000+.

## Amendment 1: harder, recent tasks (registered 2026-12-08, before any attempt on them)
Decision after the calibration above: **don't run the ceiling study. Move to tasks the model can't have seen.** Everything not mentioned here (variants, agent, verdict rule, attempts, seeds) stays as registered.

- **Source:** commits made **after 1 July 2026** in three actively developed Python libraries:
  - [sqlite-utils](https://github.com/simonw/sqlite-utils) at `ced72c7`,
  - [whenever](https://github.com/ariebovenberg/whenever) at `c21e352` (pure-Python part, `pysrc/`),
  - [cantools](https://github.com/cantools/cantools) at `53a6c6b`.

  They were picked for recent activity and light, pure-Python dependencies, before any agent attempt on them.
- **Mining and checks:** `mine-git --since 2026-07-01`, then `validate-tasks --repeats 3`. A task's tests must fail before the real commit and pass after it, 3 times in a row. 144 of 228 mined tasks passed: sqlite-utils 94, cantools 39, whenever 11. The rest already passed before the fix, or their tests can't run on this Windows machine (symlinks, system time zones, subprocesses).
- **Pool:** 40 tasks, chosen by SHA-256 of `"claude-study-2:" + task id` within each repository: all 11 from whenever, 14 from cantools and 15 from sqlite-utils. The list is in `examples/claude-md-study/tasks.recent-pool.json`. `setup.sh` recreates the repositories and the test environment.
- **Calibration:** as before. `baseline`, 2 attempts per task, seeds 20000+; **learnable** means exactly 1 of 2 passed.
- **New stopping rule:** if **fewer than 6** tasks are learnable, the study is **not run**. The calibration result is published instead. This avoids a second ceiling study.
- **Study set:** if 6 or more are learnable, the rule above applies, with `"study-set-2:"` as the hash salt:
  - 16 or more learnable: the first 16 by hash;
  - 10–15: all of them;
  - 6–9: all of them, plus 2-of-2 tasks in hash order up to 16, disclosed.
- **Disclosed:** whenever's repository has an `AGENTS.md`, which is identical for every variant. The model's exact training cutoff isn't published; July 2026 was chosen to be after it as far as is known.

## Outcome of amendment 1 (recorded 2026-12-08)
Calibration on the recent pool: 39 tasks were solved 2 of 2, **1 was learnable** (`git-3bf1b93748`, cantools) and none were solved 0 of 2. There were 0 technical failures across 80 attempts. That is fewer than 6 learnable tasks, so under the stopping rule **the tips study is not run**. The calibration results are published in [2026-12-08-claude-code-calibration.md](2026-12-08-claude-code-calibration.md).

## Amendment 2: hidden tests (registered 2026-12-17, before any calibration attempt on them)
**Decision:** the recent tasks were at the ceiling mostly because the agent was shown the tests. This amendment keeps the same 40 tasks and hides their tests. Everything not mentioned here (variants, agent model, verdict rule, attempts, seeds) stays as registered.

**Presentation**
- `lamarck hide-tests tasks.recent-pool.json --out tasks.recent-hidden.json` builds the new task file.
- The agent gets the commit message plus one line: "Implement this change in the repository. After you finish, hidden tests will check it. You may run the existing tests and add your own." It also gets the repository's test command, without file names.
- Test file names and contents are not shown.
- After the agent finishes, the real test files from the commit are written over whatever is at those paths, and only then run. So the agent can't see or edit them.
- **New task ids:** each task id gains the suffix `-h`, so no attempt from round 2 can be replayed.
- The fail-before and pass-after checks don't depend on what the agent sees, so all 40 tasks stay valid.

**Agent** (`examples/claude-md-study/lamarck-hidden.json`): the same Claude Code command with Sonnet, plus three settings.
- `--disallowedTools WebFetch WebSearch`.
- pip's package index is turned off for the agent (`PIP_NO_INDEX=1`, a dead `PIP_INDEX_URL`, `UV_OFFLINE=1`), so it can't install a released version of the library.
- **Network access is reduced, not removed.** `curl` and `git clone` from the shell still work, which is the limit of what's possible on this Windows machine without a container.
- The Opus advisor is turned off: `--settings "{\"advisorModel\":\"\"}"`. This way only Sonnet answers, as the [Haiku test](2026-12-08-sonnet-vs-haiku.md) showed is necessary.

**Calibration**
- As before: `baseline`, 2 attempts per task, seeds 20000+, saved to a new file (`tasks.hidden-calibrated.trials.jsonl`).
- **Learnable** means exactly 1 of 2 attempts passed.
- **Reported separately:**
  - tasks solved 0 of 2, which may be hard or may be underspecified (hidden tests checking names the description never gives);
  - tasks solved 2 of 2;
  - the change from round 2's 79/80 with the tests shown.

**Stopping rule:** unchanged. With fewer than 6 learnable tasks, the study is not run and the calibration is published. With 6 or more, the study set follows amendment 1's rule, with `"study-set-3:"` as the hash salt.

**Next lever if it stays at the ceiling:** larger changes, by filtering the 144 validated tasks on the number of source lines changed. That would be registered as its own amendment before it runs. The definition of "learnable" is not loosened after seeing the data.

**Checked before registering:**
- 151 offline tests, including one where the agent can't see the hidden test and its own fake test at that path is overwritten.
- `pip download cantools` fails under the agent's settings.
- One Sonnet attempt on `git-9d624188ef-h`, at seed 99999 and outside calibration, passed. It was answered by `claude-sonnet-5-5` alone, used 179k tokens and took 99 s.

## Outcome of amendment 2 (recorded 2026-12-18)
Calibration with hidden tests:
- **21 tasks solved 2 of 2, 3 learnable, 16 solved 0 of 2.**
- The learnable tasks are `git-5920f7cd81-h` (whenever), `git-9eb96a1835-h` (cantools) and `git-588a14b897-h` (sqlite-utils).
- 45 of 80 attempts passed, every one answered by `claude-sonnet-5-5`, with no technical failures.

That is fewer than 6 learnable tasks, so under the stopping rule **the tips study is not run**. Results are in [round 3 of the calibration write-up](2026-12-08-claude-code-calibration.md#round-3-the-same-tasks-with-the-tests-hidden-2026-12-18). Any next step will be registered as amendment 3 before it runs.
