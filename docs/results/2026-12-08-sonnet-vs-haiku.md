# Sonnet vs Haiku in Claude Code: INCONCLUSIVE, because "Haiku" quietly called Opus (2026-12-08)

**Result:** Claude Code with `--model haiku` passed **80 of 80** attempts, compared with 79 of 80 for Sonnet 5.5. But in **13 of the 80 Haiku attempts, part of the work was answered by Opus 5.5**, the most expensive model. Under the [pre-registered rule](2026-12-08-sonnet-vs-haiku-plan.md), a change in the answering model makes the verdict **INCONCLUSIVE**. So this test does not show that Haiku on its own matches Sonnet.

**What it costs:** the Haiku arm cost about **$11.03** API-equivalent, against Sonnet's **$16.35**. That is about a third less, not the 90% the list prices suggest. About two-thirds of the Haiku arm's cost was Opus.

## What happened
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
- **Next:** rerun the Haiku arm with the advisor turned off and Sonnet's attempts reused again, under a dated amendment to the plan, using a documented setting checked by a one-attempt canary. The per-task table is in [`examples/claude-md-study/compares/sonnet-vs-haiku/compare_report.md`](../../examples/claude-md-study/compares/sonnet-vs-haiku/compare_report.md).

## Known limits
- **Small tasks.** These are 40 tasks with given tests, from three Python libraries.
- **Internet access.** Both arms had internet access.
- **Prices are list-price estimates.** They are API-equivalent figures that Claude Code works out itself.
