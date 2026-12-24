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

## Amendment 3: one tip on all 40 hidden-test tasks (registered 2026-12-24, before any attempt of this test)
**Status: replaced by [amendment 4](#amendment-4-the-same-tip-on-80-fresh-tasks-registered-2026-12-24-before-any-attempt-of-this-test) on the day it was registered. No attempt of it was ever run.**

### What happened since amendment 2
Amendment 2 named bigger code changes as the next step if the tasks stayed at the ceiling. They didn't: they split into always solved and never solved. Bigger tasks were looked at anyway, and dropped:
- **Few usable tasks.** Raising the mining limit from 15 to 60 changed files gave 46 more tasks, and 3 passed validation. 38 failed even with the real fix, 3 already passed before it, and 2 were flaky. In a sample of 10 dropped tasks re-run, most failures came from this machine (Windows time zones, missing package metadata), not from the change being tested.
- **Size makes tasks unsolvable, not sometimes solvable.** In round 3, 14 of the 18 tasks with 40 or more changed source lines were solved 0 of 2, and only 1 was solved 1 of 2.
- **Showing the hidden tests' names (`hide-tests --names`) didn't clearly help.** In a pilot outside calibration (seed 99999), Sonnet passed 1 of 4 tasks that round 3 never solved. Four earlier pilot attempts are void: their tests ran under a Python without the libraries' dependencies.
- **The model changed during that pilot.** `--model sonnet` meant Sonnet 5.5 for the first two attempts and Sonnet 5.6 for the last two, including the one that passed. So the pilot can't separate the names from the newer model.

### Question
Does adding one line to a plain `CLAUDE.md` change how many of these tasks Claude Code solves?

> Follow the repository's existing conventions for names, errors and output.

**The tip was written after reading round 3's failures on these same 40 tasks**, many of which missed an unstated name, message or output format. A BETTER here would therefore be an in-sample result. It must be confirmed on tasks not used here before anyone claims the tip helps.

This replaces the five tips registered above. None of them has been run.

### Design
| | |
|---|---|
| Base | `variants/baseline` (`ab809409ea8c`) |
| Candidate | `variants/repo-conventions` (`899256406c4f`): the baseline plus the line above |
| Tasks | all 40 in `tasks.recent-hidden.json`, the round 3 set, with tests hidden and names not shown |
| Attempts | 2 per task and version, seeds 30000 and 30001, 160 in total. The baseline is run again; round 3's attempts are not reused |
| Agent | `lamarck-tip.json`: round 3's settings, with the model named exactly (`claude-sonnet-5-5`) |

Run from `examples/claude-md-study`, with the task environment's Python:
```bash
.taskenv/Scripts/python.exe -m lamarck.cli compare -c lamarck-tip.json --base variants/baseline --candidate variants/repo-conventions -k 2 --wait --out compares/repo-conventions
```

### Verdict rule
- **BETTER / WORSE:** the score difference exceeds 2 × the combined bootstrap noise band, **and** enough tasks move the same way (one-sided sign test over tasks, p < 0.05). That means at least 5 tasks if none move the other way.
- **INCONCLUSIVE:**
  - more than 10% of either side's attempts fail for technical reasons;
  - the answering model changes within a version;
  - or the two versions were answered by different models. Lamarck doesn't check this last one yet: it runs all baseline attempts first and compares models only within a version. It is checked by hand from the models listed in the report, and overrides the printed verdict.
- **NO CLEAR DIFFERENCE:** anything else.
- **One look.** No attempts, tasks or wording changes are added after seeing results. Usage-limit pauses are allowed, and saved attempts are never re-run.

### What this test can and can't detect
Simulated with Lamarck's own decision rule and solve rates fitted to round 3 (`power.py`, 4,000 simulated studies per row):

| If the tip really... | BETTER | WORSE | No clear difference |
|---|---|---|---|
| changes nothing | 1% | 1% | 98% |
| makes 3 of the 16 never-solved tasks solvable (75% of the time) | 11% | 0% | 89% |
| makes 5 solvable | 29% | 0% | 71% |
| makes 8 solvable | 65% | 0% | 35% |
| breaks 6 of the 21 always-solved tasks | 0% | 39% | 61% |

- **The most likely result is NO CLEAR DIFFERENCE.** Several never-solved tasks need an exact name or text that no convention reveals, such as a warning class called `PickleOffsetMismatchWarning`.
- **That result would not show that the tip is useless.** It would only make a large effect unlikely.
- **More attempts per task help little.** With 4 attempts instead of 2, at twice the cost, the odds in this table stay about the same, because the number of tasks is the limit. They rise only for weaker effects: if 8 tasks become solvable half the time, from 42% to 56%.

### Reporting
- Published whatever the result: the verdict, the per-task table, tokens per attempt, technical failures, and the models that answered.
- The Claude Code version is recorded at the start and the end. It was 2.1.358 at registration.
- **Known limit:** the agent isn't in a container, so it could still find the original repositories on the same drive, as one round 3 attempt began to. Both versions have the same access.

### Checked before registering
- All 40 tasks still fail before the real fix and pass after it, under the task environment's Python (one run each).
- `claude-sonnet-5-5` still answers when named exactly (one trivial prompt, not a task).

## Amendment 4: the same tip on 80 fresh tasks (registered 2026-12-24, before any attempt of this test)
**This replaces amendment 3 before any of its attempts ran.** The question, the tip, the baseline and the agent are the same. The tasks, the attempts per task and the noise factor change, for two reasons:
- **The tip had already seen amendment 3's tasks.** It was written after reading failures on those 40. These 80 have never been given to an agent in this study.
- **More tasks beat more attempts.** For the same 160 attempts, this design has about twice the chance of detecting a real effect (table below).

### Design
| | |
|---|---|
| Base | `variants/baseline` (`ab809409ea8c`) |
| Candidate | `variants/repo-conventions` (`899256406c4f`): the baseline plus "Follow the repository's existing conventions for names, errors and output." |
| Tasks | 80, in `tasks.fresh-hidden.json`, with tests hidden and names not shown |
| Attempts | 1 per task and version, seed 30000, 160 in total |
| Agent | `lamarck-tip-fresh.json`: Claude Code with `claude-sonnet-5-5` named exactly, the same command as amendment 3 |
| Noise factor | 1 × the combined band, not 2 ×. The factor of 2 was there because five tips were compared at once. This is one comparison |

**How the 80 were chosen.** Amendment 1 validated 144 tasks, and 104 of them were never used. The 80 with the most changed source lines were taken (10 to 611 lines, ties by task id). They are 61 from sqlite-utils and 19 from cantools. The 24 smallest were left out because in round 3 tasks under 40 lines were nearly always solved (18 of 22 on both attempts), so they can't show an improvement. A first draw by hash was discarded for that reason, before any attempt on any of these tasks.

Run from `examples/claude-md-study`, with the task environment's Python:
```bash
.taskenv/Scripts/python.exe -m lamarck.cli compare -c lamarck-tip-fresh.json --base variants/baseline --candidate variants/repo-conventions -k 1 --wait -y --out compares/repo-conventions-fresh
```

### Verdict rule
- **BETTER / WORSE:** the score difference exceeds 1 × the combined noise band, **and** enough tasks move the same way (one-sided sign test over tasks, p < 0.05). With one attempt per task, Lamarck's noise band resamples tasks, which is the more cautious of its two methods.
- **INCONCLUSIVE, NO CLEAR DIFFERENCE and "one look":** as in amendment 3, including the check by hand that both versions were answered by the same model.

### What this test can and can't detect
From `power_fresh.py`, 4,000 simulated studies per row. "Solvable" means solved 75% of the time. The first block assumes the share of never-solved tasks seen in round 3, which is also what these tasks' sizes predict (about 32 of 80). The second assumes the tasks turn out easier.

| Never solved without the tip | If the tip really... | BETTER | WORSE |
|---|---|---|---|
| 32 of 80 | changes nothing | under 1% | under 1% |
| | makes 6 of them solvable | 19% | 0% |
| | makes 10 solvable | 54% | 0% |
| | makes 16 solvable | 91% | 0% |
| | breaks 12 always-solved tasks | 0% | 71% |
| 16 of 80 | changes nothing | 1% | 1% |
| | makes 5 of them solvable | 16% | 0% |
| | makes 8 solvable | 40% | 0% |

A modest benefit can still be missed, so NO CLEAR DIFFERENCE would not show that the tip is useless.

### Reporting and limits
- Published whatever the result, with the same contents as amendment 3. Claude Code was 2.1.358 at registration.
- **Two libraries only.** The result covers sqlite-utils and cantools, mostly the first.
- **Not in a container.** The agent could still find the original repositories on the same drive. Both versions have the same access.
- **Order.** Lamarck runs all baseline attempts before the candidate's, so a change in the service between them could affect one side only.

### Checked before registering
- All 80 tasks still fail before the real fix and pass after it, under the task environment's Python (one run each, after three each in amendment 1).
- None of the 80 shares a commit with the 40 used before, and no prompt names a hidden test file.

## Outcome of amendment 4 (recorded 2026-12-25)
**NO CLEAR DIFFERENCE:** 50 of 80 tasks solved without the tip, 52 with it (+2.5 points, noise band 7.6). 3 tasks were solved only with the tip and 1 only without it. All 160 attempts were answered by `claude-sonnet-5-5`, with no technical failures, and Claude Code stayed at 2.1.358. Nothing was changed or added after the first attempt. Full write-up: [2026-12-25-repo-conventions-tip.md](2026-12-25-repo-conventions-tip.md).
