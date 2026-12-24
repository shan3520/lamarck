# Does "follow the repository's conventions" in CLAUDE.md help Claude Code?

**No clear difference.** Adding the line below took Claude Code with Sonnet 5.5 from 50 to 52 of 80 tasks solved. That is well within luck.

> Follow the repository's existing conventions for names, errors and output.

The test was [registered as amendment 4](2026-12-08-claude-md-study-plan.md#amendment-4-the-same-tip-on-80-fresh-tasks-registered-2026-12-24-before-any-attempt-of-this-test) before its first attempt, and run as registered on 2026-12-24 and 25.

## Result
| | Without the tip | With the tip |
|---|---|---|
| Tasks solved (1 attempt each) | 50 / 80 (62.5%) | 52 / 80 (65.0%) |
| sqlite-utils | 38 / 61 | 39 / 61 |
| cantools | 12 / 19 | 13 / 19 |
| Tokens per attempt | 281k | 299k (+6%) |
| Median agent time | 57 s | 64 s |

- **Verdict: NO CLEAR DIFFERENCE.** +2.5 points, against a noise band of 7.6 points.
- **Tasks that changed:** 3 were solved only with the tip and 1 only without it. The other 76 came out the same. A winner needed at least 5 tasks moving one way with none moving the other.
- **Checks the plan required:** all 160 attempts were answered by `claude-sonnet-5-5` alone, there were no technical failures, and Claude Code was 2.1.358 at the start and the end.
- **Cost:** about $26 at API prices (one attempt didn't report its cost). It ran on a subscription and paused for usage limits.

The [full report](../../examples/claude-md-study/compares/repo-conventions-fresh/compare_report.md) lists every task.

## What it does and doesn't show
- **A large benefit is unlikely.** 30 tasks went unsolved without the tip, close to the 32 the plan assumed. If the tip had made 16 such tasks solvable, this test would have said BETTER about 91% of the time.
- **A small benefit is still possible.** If it had made 6 solvable, the test would have caught it only about 19% of the time.
- **One model, one wording, two libraries,** and tasks chosen for having larger changes. The hidden tests also demand details the agent was never told, which is stricter than most real work.

## Why the tip had little to work with
*This part wasn't planned in advance. It comes from reading the failures afterwards.*

- **Failures repeat.** Of the 30 tasks unsolved without the tip, 27 were also unsolved with it, often on the same detail.
- **Many need a name that can't be looked up.** In 6 tasks, both attempts lacked a name the hidden tests use, such as a class called `Check` or `Unique` that didn't exist yet.
- **Others need exact wording.** For example, one test expects "already been applied" where Claude wrote "already-applied".
- **Most misses are small.** 33 of the 58 failed attempts failed 3 or fewer tests.

Existing conventions don't settle choices like these. In practice, a task description that states the names and messages that matter would probably do more than a general line in `CLAUDE.md`. This study didn't test that.
