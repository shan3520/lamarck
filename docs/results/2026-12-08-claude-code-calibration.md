# Claude Code solved 79 of 80 real tasks, twice each, even from commits after its likely training cutoff (2026-12-08)

**Round 2 summary:** on 40 tasks taken from commits made after 1 July 2026, Claude Code with Sonnet 5.5 solved **39 on both attempts** and **1 on one attempt of two**. It failed none outright. Under the pre-registered stopping rule (fewer than 6 learnable tasks), the tips study was **not run**. Details are [below](#round-2-recent-commits).

## Round 1: older commits from popular libraries

**Finding:** Claude Code with Sonnet 5.5 solved **39 of 40** real tasks from the git history of three popular Python libraries, in **both** of its attempts at each. It failed the 40th both times, but that task's test is broken: it fails at random whatever the code does.

This was the calibration step of the [pre-registered CLAUDE.md tips study](2026-12-08-claude-md-study-plan.md). It was meant to find tasks Claude Code sometimes solves and sometimes doesn't, because only those tasks can show whether a tip helps. It found none.

## Setup
- **Agent:** Claude Code CLI, `--model sonnet` (every attempt was answered by `claude-sonnet-5-5`), non-interactive, with the plain baseline `CLAUDE.md`: "You are a software engineer working in this repository. Implement the requested change."
- **Tasks:** 40 tasks, hash-sampled from 74 validated tasks mined from itsdangerous, python-slugify and more-itertools. Each one's tests fail before the real commit and pass after it. The agent gets the commit message and the test files, and works in a snapshot with no git history.
- **Attempts:** 2 per task, 80 in all. There were no technical failures.

## Result
| | |
|---|---|
| Solved on both attempts | 39 tasks |
| Failed on both attempts | 1 task: broken test, see below |
| Solved on exactly 1 attempt ("learnable") | **0 tasks** |
| Time per attempt | about 35–170 s |
| Tokens per attempt | about 174k on average, mostly cached reads |
| API-equivalent price | about $9.60 for all 80 attempts (on a subscription it counts against plan limits instead) |

## The broken task
`git-6887a7bd5a` (more-itertools, "Add running_median") tests against `Fraction(randrange(-500, 500), randrange(1_000))`. The denominator is sometimes 0, so the test fails in roughly 40% of runs, whatever the implementation does.

In both attempts Claude Code worked this out and said so instead of editing the test, which it had been told not to do. Lamarck's task check had accepted the task because the test happened to pass once with the real fix.

**Fix:** `validate-tasks` now runs the tests 3 times with the real fix (`--repeats`) and drops any task that fails one of those runs.

The same task was in [Showcase 2](2026-10-21-showcase-agent-settings.md), where it scored 0/4 on both sides. That verdict is unchanged.

## What it means
- **Older tasks from popular libraries are too easy for Sonnet 5.5.** The tasks come from libraries that have been public and widely used for years, so the model may remember some of these fixes. Even where it doesn't, the changes are small and come with their tests.
- **A ceiling hides harm, and hides help even more.** When the baseline solves everything, an instruction change can only show up if it makes things worse. A study of tips needs tasks the agent sometimes fails.
- **Next:** the study moved to tasks from commits made **after 1 July 2026** (round 2, below).

Per-task calibration results: [`examples/claude-md-study/round1-calibration-report.json`](../../examples/claude-md-study/round1-calibration-report.json).

## Round 2: recent commits
- **Tasks:** 40 tasks from commits made after 1 July 2026 in [sqlite-utils](https://github.com/simonw/sqlite-utils) (15), [cantools](https://github.com/cantools/cantools) (14) and [whenever](https://github.com/ariebovenberg/whenever) (11). They were hash-sampled from 144 tasks that passed the fail-before, pass-after-3-times check. The pool and rules were [registered before any attempt](2026-12-08-claude-md-study-plan.md#amendment-1-harder-recent-tasks-registered-2026-12-08-before-any-attempt-on-them).
- **Same agent and instructions as round 1**, 2 attempts per task, 80 attempts in all. There were no technical failures, and every attempt was answered by `claude-sonnet-5-5`. The run paused twice for the 5-hour plan limit and once for an internet drop, and resumed without losing work.

| | sqlite-utils | cantools | whenever | Total |
|---|---|---|---|---|
| Solved on both attempts | 15 | 13 | 11 | **39** |
| Solved on 1 of 2 | 0 | 1 | 0 | **1** |
| Failed both | 0 | 0 | 0 | 0 |

| Per attempt | |
|---|---|
| Time | median 51 s, longest 6.8 min |
| Tokens | about 357k on average, mostly cached reads (twice round 1) |
| API-equivalent price | about $16.35 for all 80 (on a subscription it counts against plan limits instead) |

**The one miss** was a cantools refactor that splits a 2,000-line file into a loader and a writer. In the failed attempt, a script Claude wrote to do the split deleted the original file. With no git history to restore it, Claude copied the two new files from a released cantools version. That code didn't fit this older checkout, and 117 tests failed. Claude reported all of this plainly in its final message.

### What round 2 shows
- **Recent tasks are not much harder for this agent.** Being newer than the model's training data didn't create failures. Sonnet 5.5 solves "here are the failing tests, make them pass" tasks from these libraries almost every time, whether it could remember them or not.
- **So an instruction study on this kind of task can't show benefits.** With the baseline at 99%, a tip has no room to help. To see differences, tasks need to be harder or less spelled out: bigger changes, no tests handed over, or vaguer descriptions.
- **The snapshot without `.git` is not a full sandbox.** The agent can still reach the internet, and in one attempt it took code from a released version of the library. For this task that release came after the target change, so it contained a version of the answer. Here it didn't help, because the code didn't fit and the attempt failed. A search of the saved output found no other attempt that mentions it. Lamarck keeps only the end of each attempt's output, so this check is not complete. Studies where this matters should run the agent with no network access.

Per-task results: [`round2-calibration-report.json`](../../examples/claude-md-study/round2-calibration-report.json).

## Round 3: the same tasks with the tests hidden (2026-12-18)
The same 40 recent tasks, under [amendment 2](2026-12-08-claude-md-study-plan.md#amendment-2-hidden-tests-registered-2026-12-17-before-any-calibration-attempt-on-them), registered before any attempt. What changed:
- **Tests hidden:** the agent got only the commit message and the repository's test command. The real tests were written in after it finished.
- **Less internet:** pip's package index was turned off and the web tools were blocked.
- **No advisor:** the Opus advisor was off.

| | Tests shown (round 2) | Tests hidden (round 3) |
|---|---|---|
| Attempts passed | 79 / 80 | **45 / 80** |
| Tasks solved on both attempts | 39 | 21 |
| Solved on 1 of 2 ("learnable") | 1 | **3** |
| Failed both attempts | 0 | **16** |
| Time per attempt | median 51 s | median 56 s, longest 6.3 min |
| API-equivalent price, 80 attempts | $16.35 | $12.95 |

Every attempt was answered by `claude-sonnet-5-5` alone, with no technical failures.

**By repository:**
- sqlite-utils: 10 solved, 1 learnable, 4 failed both.
- cantools: 7 solved, 1 learnable, 6 failed both.
- whenever: 4 solved, 1 learnable, 6 failed both.

### What round 3 shows
- **Hiding the tests is what made the tasks hard.** The tasks, model and instructions were the same as round 2, but the pass rate fell from 99% to 56%.
- **The tasks split into "always" and "never".** 37 of 40 tasks went 2/2 or 0/2. Only 3 are learnable, which is fewer than the 6 the stopping rule needs, so **the tips study is again not run**.
- **Most failures are near misses on details the description doesn't give.**
  - Half of the 35 failed attempts failed 3 or fewer of the hidden tests: an exit code, an error message's wording, the exact SQL text, one edge case.
  - Only 3 failed attempts hit a missing name (an import or attribute the description never mentions).
  - So many "walls" are probably underspecified rather than beyond the model. They might still be solvable with better habits, such as following the repository's existing conventions. Even so, they are not counted as learnable, because the registered definition isn't changed after seeing data.
- **The network block worked.**
  - Sonnet again broke the cantools file split (`git-3bf1b93748-h`) by deleting the 2,400-line original before copying it. Both attempts.
  - This time `pip download cantools` failed, so it couldn't take a released version. It stopped and asked for the file back.
- **A remaining leak path:** in one of those attempts, the agent started searching the whole drive for a copy of the file, and the search was stopped before it finished. The repositories the tasks come from sit on the same drive, with full history. A study that must rule out copying should run the agent in a container that can't see them.

Per-task results: [`round3-calibration-report.json`](../../examples/claude-md-study/round3-calibration-report.json).
