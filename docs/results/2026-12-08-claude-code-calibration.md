# Claude Code solved 39 of 40 real bug-fix tasks, twice each (2026-12-08)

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
- **Next:** the study moves to tasks mined from commits made **after 1 July 2026** in three actively developed libraries (sqlite-utils, whenever, cantools). A new calibration on those tasks is registered before any study attempt; see the plan's amendment.

Per-task calibration results: [`examples/claude-md-study/round1-calibration-report.json`](../../examples/claude-md-study/round1-calibration-report.json).
