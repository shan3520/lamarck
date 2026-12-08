# Pre-registered plan: can Haiku replace Sonnet in Claude Code? (2026-12-08)

*Registered before any Haiku attempt on these tasks. Results are published whatever they show.*

## Question
Claude Code with Sonnet 5.5 solved 79 of 80 attempts on 40 tasks from recent real commits ([calibration](2026-12-08-claude-code-calibration.md#round-2-recent-commits)). Does the much cheaper Haiku 5.5 solve as many, and at what cost?

## Design
- **Tasks:** the same 40 tasks, `examples/claude-md-study/tasks.recent-pool.json`, from sqlite-utils, cantools and whenever commits made after 1 July 2026.
- **Instructions:** the same baseline `CLAUDE.md` on both sides: "You are a software engineer working in this repository. Implement the requested change."
- **Base:** Sonnet 5.5, `agents/claude-code-sonnet.json`. Its 80 attempts are the **round-2 calibration attempts, reused**: 2 per task, already published. They are relabelled from seeds 20000–20001 to 30000–30001. The seed is only a label for Claude Code; it doesn't change the command or the model, so the attempts are interchangeable. Reusing them saves 80 Sonnet runs.
- **Candidate:** Haiku 5.5, `agents/claude-code-haiku.json`. It is identical apart from `--model haiku`. 2 attempts per task, 80 in all.
- **Command:** `lamarck compare -c lamarck-models.json --base-agent agents/claude-code-sonnet.json --candidate-agent agents/claude-code-haiku.json -k 2 --out compares/sonnet-vs-haiku --wait`

## Verdict rule, fixed now
- This is a single comparison, so `noise_mult = 1.0`, Lamarck's default.
- **WORSE / BETTER:** Haiku's score minus Sonnet's falls outside the combined bootstrap noise band.
- **NO CLEAR DIFFERENCE:** otherwise.
- **INCONCLUSIVE:** more than 10% of either side's attempts fail for technical reasons, or the model answering changes between attempts.

## Reporting
- The verdict and the per-task table.
- Tokens per attempt.
- **API-equivalent price per attempt and per solved task**, from Claude Code's own `total_cost_usd`. On a subscription, this stands for how much of the plan's usage limit each side uses.

## Known limits
- **Small tasks.** 40 tasks with given tests from three Python libraries. A tie here doesn't mean Haiku matches Sonnet on harder work.
- **Internet access.** The agent has internet access in both arms. See the calibration write-up for one attempt that used released library code.

## Amendment 2: Haiku with the advisor off (registered 2026-12-08, before any attempt of this arm)
**Why:** the first run was [INCONCLUSIVE](2026-12-08-sonnet-vs-haiku.md). In 13 of 80 Haiku attempts, Opus 5.5 answered part of the work, most likely through Claude Code's advisor tool.

**What changes:** only the candidate agent. `agents/claude-code-haiku-no-advisor.json` is the same command plus `--settings "{\"advisorModel\":\"\"}"`, which turns the advisor off for that run only. The user's own settings are not changed.
- **Checked beforehand:** a one-question canary asked Haiku to consult its advisor.
  - Without the setting, the answer came from `claude-haiku-5-5` and `claude-opus-5-5`.
  - With it, only `claude-haiku-5-5` answered, and the agent said it had no advisor tool.

**Base:** Sonnet's same 80 attempts, reused again. None of them called another model.

**Output:** a new directory, `compares/sonnet-vs-haiku-solo`, so that none of the first run's attempts are reused.

**Verdict rule and reporting:** unchanged. `noise_mult` is 1.0, and any second answering model makes the result INCONCLUSIVE.
