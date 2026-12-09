# Sonnet vs Haiku in Claude Code: Haiku alone solved every task at about 30% of the price (2026-12-08)

**Final result** ([re-test, amendment 2](#re-test-haiku-with-the-advisor-off)):
- **Score:** Claude Code with Haiku 5.5, with its Opus advisor turned off, passed **80 of 80** attempts. Sonnet 5.5 passed **79 of 80**.
- **Cost:** Haiku cost about **$5.01** API-equivalent, against Sonnet's **$16.35**.
- **Trade-off:** Haiku was about twice as slow and used about 3 times as many tokens.
- **Verdict:** Lamarck's pre-registered verdict is **BETTER** for Haiku. That rests on one task, though. Under the [stricter rule added on 2026-12-09](#re-test-haiku-with-the-advisor-off) it reads **NO CLEAR DIFFERENCE**, so the honest reading is: **on these tasks, Haiku did at least as well as Sonnet for about 30% of the price.**

**First run** (below): INCONCLUSIVE. In 13 of 80 Haiku attempts, Claude Code's advisor sent part of the work to Opus 5.5, so they were not Haiku-only.

## First run: what happened
- Both arms used the same 40 tasks, the same baseline `CLAUDE.md` and the same command. The only difference was `--model sonnet` against `--model haiku`. Sonnet's 80 attempts were reused from [round 2 of calibration](2026-12-08-claude-code-calibration.md#round-2-recent-commits), as planned.
- No attempt failed for technical reasons in either arm. Every Sonnet attempt was answered by `claude-sonnet-5-5` alone.
- In 13 Haiku attempts, Claude Code's own per-model usage report lists `claude-opus-5-5` next to `claude-haiku-5-5`. No subagents were started in those attempts.
- One record names the call outright: an `advisor_message` answered by `claude-opus-5-5`, which is Claude Code's built-in advisor. The other 12 show the same pattern: a single large Opus input with no cached reads. Lamarck stores only the last 4,000 characters of each attempt's output, so in those 12 the part of the record that would name the call is cut off. The advisor is the likely cause in all 13, but only one is confirmed.
- Sonnet called Opus in none of its 80 attempts.
- Lamarck caught this automatically. Its model guard saw two models answering the candidate and refused to give a verdict.

## Numbers
| | Sonnet arm | Haiku arm |
|---|---|---|
| Attempts passed | 79 / 80 | 80 / 80 |
| Lamarck verdict | | **INCONCLUSIVE** (model changed) |
| Attempts where Opus answered part | 0 | 13 |
| Tokens per attempt, mostly cached reads | about 357k Sonnet | about 838k Haiku + 18k Opus |
| Time per attempt | median 51 s | median 95 s, longest 10.8 min |
| API-equivalent price, all attempts | **$16.35** | **≈ $11.03**: $3.78 Haiku + $7.25 Opus |
| Price per solved task-attempt | $0.21 | ≈ $0.14 |

The Haiku arm's price is a lower bound: one attempt, `git-b1df3d7f1c`, used Opus but its cost was cut off in the stored output. On a subscription, these prices stand for how much of the plan's usage limit each arm takes up.

## Where Opus was called
Opus answered part of both attempts on five tasks:
- `git-7cf61495b1`: Python pattern grammar
- `git-de5ca0cbc4`: optional-seconds patterns
- `git-04ff4000e3`: resolution, shift and difference helpers
- `git-5276912e88`: cantools ParseError
- `git-4d20690df7`: cantools SYM signals

It answered part of one attempt on three more:
- `git-18ff77d0b1`: unpickling
- `git-b1df3d7f1c`: zoned pickles
- `git-9d624188ef`: sqlite-utils `upsert_all`

All 13 of those attempts passed.

**Sonnet's one miss:** `git-3bf1b93748` is the cantools file split, where Sonnet deleted the original file in one attempt. Haiku solved it on both attempts with no Opus help.

## What it means
- **"Haiku in Claude Code" is not only Haiku.** On the harder tasks, Haiku asked Opus for help, and that help is most of the cost. Anyone comparing models in Claude Code needs to check which models actually answered, not just which `--model` they passed. Lamarck does this check by default.
- **The real saving was about a third, not 90%.** Haiku's own tokens cost about 23% of the Sonnet arm. The Opus calls more than doubled that.
- **We can't yet say Haiku alone would score 80 of 80.** The tasks where Opus helped are exactly the ones in doubt.
- The per-task table is in [`examples/claude-md-study/compares/sonnet-vs-haiku/compare_report.md`](../../examples/claude-md-study/compares/sonnet-vs-haiku/compare_report.md).

## Re-test: Haiku with the advisor off
- **What changed:** this was registered as [amendment 2](2026-12-08-sonnet-vs-haiku-plan.md#amendment-2-haiku-with-the-advisor-off-registered-2026-12-08-before-any-attempt-of-this-arm) before it ran. It used the same command plus `--settings "{\"advisorModel\":\"\"}"`, which turns Claude Code's advisor off for that run. A one-question canary confirmed the setting works.
- **Base:** Sonnet's same 80 attempts, reused.
- **Results directory:** a fresh one, so no attempt from the first run was reused.
- **Clean run:** every Haiku attempt was answered by `claude-haiku-5-5` alone. There were no technical failures. The run paused once for the 5-hour plan limit and then resumed.

| | Sonnet 5.5 | Haiku 5.5, advisor off |
|---|---|---|
| Attempts passed | 79 / 80 | **80 / 80** |
| Tasks solved on both attempts | 39 / 40 | **40 / 40** |
| Lamarck verdict (`noise_mult` 1.0, pre-registered) | | **BETTER**, +1.2 pts, noise band 0.9 pts |
| Tokens per attempt, mostly cached reads | about 357k | about 1.07M |
| Time per attempt | median 50 s, longest 6.8 min | median 113 s, longest 9.1 min |
| API-equivalent price, all 80 attempts | **$16.35** | **≈ $5.01** |
| Price per passed attempt | $0.21 | **≈ $0.06** |

One Haiku attempt's cost was cut off in the stored output, so Haiku's total is a lower bound. At the average attempt's cost, the true total is about $5.07.

**Read the verdict with care.** The whole difference is one task, `git-3bf1b93748`. That is the cantools file split, where one of Sonnet's attempts deleted the original file. Haiku solved it both times.
- Lamarck's bootstrap noise band is very narrow when almost every task is solved every time. So a single failed attempt clears it.
- A paired sign test over tasks (1 task differs, 39 tie) gives p = 1.0, which is no evidence either way.
- So "BETTER" is what the pre-registered rule says, but the defensible claim is **"no sign Haiku is worse here, at about 30% of the price."**
- This was a weakness in Lamarck's verdict rule when the baseline is at the ceiling. **It is fixed as of 2026-12-09.** A verdict now also needs enough tasks moving the same way: a one-sided sign test over tasks, p < 0.05. Under the new rule, this test reads **NO CLEAR DIFFERENCE**. The pre-registered verdict above stays as it was registered.

### What the re-test means
- **For small, well-specified tasks with tests in Claude Code, Haiku 5.5 is a credible cheaper choice.** It solved all 40 tasks for about 30% of Sonnet's API-equivalent price.
- **It is slower.** On these tasks it took about twice the time and 3 times the tokens. Haiku's tokens are much cheaper, so it still comes out ahead on cost.
- **In this Claude Code setup, the advisor was on, so Haiku called Opus.** That made the first run cost about twice as much. Whether that's worth it depends on the work. These tasks didn't need it.
- **Harder or vaguer work was not tested.** This result says nothing about large or open-ended changes.

Per-task table: [`compares/sonnet-vs-haiku-solo/compare_report.md`](../../examples/claude-md-study/compares/sonnet-vs-haiku-solo/compare_report.md).

## Known limits
- **Small tasks.** These are 40 tasks with given tests, from three Python libraries.
- **Internet access.** Both arms had internet access.
- **Prices are list-price estimates.** They are API-equivalent figures that Claude Code works out itself.
