# Lamarck reference

## CLI

### `lamarck demo`
Runs the full loop in a simulated world: no API key, no cost. Not evidence about real models.

| Option | Default | Meaning |
|---|---|---|
| `--iterations` | 10 | Search iterations |
| `--seed` | 0 | Random seed |
| `--out` | `runs/demo` | Run directory |

### `lamarck init DIR`
Creates `DIR/lamarck.json` and `DIR/harness/`.

| Option | Meaning |
|---|---|
| `--from FILE` | Seed the harness from an existing `CLAUDE.md` / `AGENTS.md` |

### `lamarck mine-git`
Turns commits that changed both source and tests into tasks.

| Option | Default | Meaning |
|---|---|---|
| `--repo` | `.` | Repository to mine |
| `--test-cmd` | `{python} -m pytest -q {tests}` | Verifier command. `{tests}` is replaced by the task's test files; `{python}` by the interpreter Lamarck runs in |
| `--out` | `tasks.json` | Output task file |
| `--max-commits` | 300 | How far back to look |
| `--max-tasks` | 60 | Stop after this many tasks |
| `--heldout` | 0.3 | Fraction of tasks held out (deterministic, hash-based) |

Skipped automatically: merge commits, root commits, commits touching more than 15 files, commits with no added or modified test file.

### `lamarck hide-tests TASKS --out FILE`
Makes harder versions of git-mined tasks.
- **What the agent gets:** only the change description (the commit message) and the repository's test command, without file names. The task's tests are not shown.
- **How it's checked:** after the agent finishes, the real test files are written over whatever is at those paths, and then run. So the agent can neither see nor edit them.
- **New ids:** each converted task's id ends in `-h`, so attempts saved for the shown-tests version are never replayed.
- **Some tasks become impossible rather than hard.** Hidden tests may check names the description never mentions. Calibration sets those aside, because they are solved on no attempt.
- **`--names`:** a middle step. The test code stays hidden, but the prompt also lists the names of the tests the commit adds or changes (for example `tests/test_upsert.py::test_upsert_empty_record_errors`), at most 40 of them. If the commit changed test data rather than single test functions, the test file names are listed instead. These tasks' ids end in `-n`.

### `lamarck validate-tasks TASKS --out FILE`
Keeps only tasks whose tests **fail** on the base snapshot (with the new tests written in) and **pass** at the fixing commit. Prints `OK` / `DROP` and the reason for each task.

| Option | Default | Meaning |
|---|---|---|
| `--max-seconds` | 120 | Drop tasks whose tests are slower than this |
| `--heldout` | (keep) | Re-assign the train/held-out split with this held-out fraction |

### `lamarck calibrate -c CONFIG`
Runs the seed harness on every task in the config's task file and keeps only **learnable** tasks: ones the agent sometimes solves. A **wall** (never solved) or an already-solved task gives every candidate harness the same score, so it only adds cost and noise. Run it after `validate-tasks` and before `run`, then point `"tasks"` in the config at the output.

| Option | Default | Meaning |
|---|---|---|
| `--out` | `tasks.calibrated.json` | Calibrated task file. Also writes `<out>.report.json` (per-task score and zone) and `<out>.trials.jsonl` (saved rollouts) |
| `-k` | 2 | Rollouts per task |
| `--low` / `--high` | 0 / 0.9 | Score at or below `--low` is a wall; at or above `--high` is already solved |
| `--heldout` | (keep) | Re-assign the train/held-out split with this held-out fraction |
| `--workers` | `evolve.workers` | Parallel agent runs |
| `-y, --yes` | | Don't ask for confirmation |
| `--wait` / `--max-wait` | off / 12 h | On a quota, throttle or network outage, wait and continue instead of pausing |

Calibration uses its own seeds, and its rollouts are never reused by `run`. Tasks are *selected* on these outcomes, so reusing them would flatter every later candidate (regression to the mean). It is resumable: after a pause, rerun the same command.

### `lamarck compare`
A/B test of two **agent variants** on the config's verified tasks. The variants may differ in:
- **instructions** (`--base` / `--candidate`): a single file such as `CLAUDE.md`, or a harness directory (`system.md`, `rules.md`, `skills/`);
- **agent settings or model** (`--base-agent` / `--candidate-agent`): a JSON target spec, such as a different step budget, memory, timeout or model. A whole `lamarck.json` also works; its `target` is used.

Anything not given defaults to the config's harness and target. Both variants run on the same tasks with the same number of attempts and the same seeds (30000 and up, disjoint from `run`, `calibrate` and `confirm`). Each variant's attempts are saved separately (`trials-base.jsonl`, `trials-candidate.jsonl`): saved attempts are keyed by instructions, so variants that share instructions would otherwise collide.

**Verdict:**
- **BETTER** / **WORSE** need both of these:
  - The score difference exceeds `gate.noise_mult` × the combined bootstrap noise band.
  - Enough tasks moved the same way, by a one-sided sign test over the tasks whose score changed, with p < 0.05. If no task moved the other way, that means at least 5 tasks. If some did, it takes more: 6 up and 1 down is not enough, 7 up and 1 down is.
- **NO CLEAR DIFFERENCE**: either check fails.
- **Why the second check:** when the base solves nearly every task, the noise band shrinks to almost nothing. In the [Sonnet vs Haiku test](results/2026-12-08-sonnet-vs-haiku.md), a single attempt on a single task cleared it.
- **INCONCLUSIVE**: fewer than `gate.min_heldout_rollouts` attempts per version, or the models answering one side changed between attempts. Lamarck reads which models answered from agents that report them, such as Claude Code's JSON output. A gateway falling back to another model would otherwise be measured as an effect of your change.

The report also gives the noise band itself, which is the smallest difference this test could have detected, and how many tasks scored higher, lower and the same.

**Exit codes**, for CI: `0` better, `2` no clear difference or inconclusive, `3` worse, `4` paused.

| Option | Default | Meaning |
|---|---|---|
| `-c, --config` | `lamarck.json` | Config: tasks and target |
| `--base`, `--candidate` | the config's harness | Current and proposed instructions (file or directory) |
| `--base-agent`, `--candidate-agent` | the config's target | Current and proposed agent settings: a JSON target spec or a `lamarck.json` |
| `-k` | 4 | Attempts per task and version |
| `--split` | `all` | `all`, `train` or `heldout`. Use `heldout` if the candidate was tuned on the train tasks |
| `--out` | `compares/<base id>-vs-<candidate id>` | Output directory: `compare_plan.json`, `trials-base.jsonl`, `trials-candidate.jsonl`, `compare.json`, `compare_report.md` |
| `--workers` | `evolve.workers` | Parallel agent runs |
| `-y`, `--wait`, `--max-wait`, `--allow-sleep` | | As for `run` |

The plan is written before any attempt runs. Re-running the same command resumes from saved attempts. Running a *different* plan into the same `--out` is refused, so a test can't be quietly repeated until it passes.

### `lamarck confirm RUN_DIR`
One **pre-registered** re-test of a finished run's held-out verdict, for when it lands inside the noise band. The seed and best harnesses get `--extra-k` more rollouts on the *same* held-out tasks, with seeds the run never used. These are pooled with the run's own held-out rollouts, and the run's gate is applied once: the noise band plus the sign test over tasks, as for `compare`.

- The plan (tasks, rollouts, seeds, rule) is written to `RUN_DIR/confirmation_plan.json` before anything runs, and it can't be changed afterwards.
- The result goes to `RUN_DIR/confirmation.json`. A second confirmation of the same run is refused: re-testing until something passes is p-hacking.

| Option | Default | Meaning |
|---|---|---|
| `--extra-k` | 8 | New rollouts per held-out task and harness |
| `-y`, `--wait`, `--max-wait`, `--allow-sleep` | | As for `run` |

### `lamarck run`
Evolves the harness.

| Option | Meaning |
|---|---|
| `-c, --config` | Config file (default `lamarck.json`) |
| `--out` | Run directory (default `runs/<timestamp>` next to the config) |
| `--resume RUN_DIR` | Continue a paused run. Config and output come from `RUN_DIR/run_meta.json` |
| `-y, --yes` | Don't ask for confirmation before calling models |
| `--wait` | When a rolling daily quota is reached, wait until it frees up and continue, instead of pausing |
| `--max-wait` | With `--wait`: longest single wait, in hours (default 12) |
| `--allow-sleep` | Let the computer idle-sleep. By default `run` and `calibrate` ask the OS not to idle-sleep while they run (Windows); a sleeping PC freezes agents mid-attempt and drops the network on every wake |

`.env` is loaded from the config's folder and the current folder. Variables already set in the environment take precedence.

### Exit codes (`run`)
| Code | Meaning |
|---|---|
| 0 | **SHIP**: a variant beat the seed on held-out tasks by more than the noise band, and enough held-out tasks improved (sign test p < 0.05, so at least 5) |
| 1 | Aborted at the confirmation prompt |
| 2 | Not shipped: DO NOT SHIP, INCONCLUSIVE, or no variant beat the seed |
| 4 | **Paused**: out of credits/quota, or an authentication error. Progress is saved; fix the cause, then `--resume` |

## `lamarck.json`
```json
{
  "harness_dir": "harness",
  "tasks": "tasks.json",
  "requests_per_minute": 20,
  "target":   {"type": "command", "harness_file": "AGENT.md", "agent_cmd": "{python} -m lamarck.agents.mini --model qwen/qwen3.8-27b --prompt-file {prompt_file}"},
  "proposer": {"type": "llm", "provider": "groq", "model": "openai/gpt-oss-120b", "effort": "medium", "n_proposals": 1},
  "evolve":   {"iterations": 3, "proposals_per_iter": 1, "k_screen": 1, "k_confirm": 2, "k_heldout": 2, "workers": 1},
  "gate":     {}
}
```
Paths are relative to the config file.

### Top level
| Key | Default | Meaning |
|---|---|---|
| `harness_dir` | `harness` | Folder of `.md` components: `system.md`, `rules.md`, `skills/*.md` |
| `tasks` | `tasks.json` | Task file. Relative `meta.repo` paths inside it resolve against its folder |
| `requests_per_minute` | none | Client-side rate limit for LLM calls in this process |

### `target`
| `type` | Fields |
|---|---|
| `llm` (alias `anthropic`) | `provider` (`anthropic` \| `groq`, default `anthropic`), `model`, `effort` (`low`/`medium`/`high`, or `null` for models without effort), `max_tokens` (default 4000). The harness becomes the system prompt and the task the user message: one call per rollout. |
| `command` | `agent_cmd` (template with `{prompt_file}`, `{workdir}`, `{python}`), `harness_file` (default `CLAUDE.md`), `timeout` seconds (default 1800), `env`, which holds extra environment variables for the agent. For example, `{"PIP_NO_INDEX": "1"}` stops it installing released packages. Runs a coding agent in a snapshot; see the agent protocol below. |
| `simulated` | none. For tests and demos. |

### `proposer`
| `type` | Fields |
|---|---|
| `llm` (alias `anthropic`) | `provider`, `model`, `effort` (default `high`), `n_proposals` (default 3) |
| `scripted` | none. For tests and demos. |

### `evolve`
| Key | Default | Meaning |
|---|---|---|
| `iterations` | 8 | Search iterations |
| `proposals_per_iter` | 3 | Proposals evaluated per iteration |
| `k_screen` | 2 | Rollouts per train task for the cheap screen |
| `k_confirm` | 4 | Total rollouts per train task after confirmation (must exceed `k_screen`) |
| `k_heldout` | 4 | Rollouts per held-out task, for the seed and for the best variant |
| `beta` | 0.3 | Chance of picking a random archive node instead of the best lineage |
| `merge_every` | 3 | Try merging complementary variants every N iterations (0 = never) |
| `budget_start`, `budget_end` | 3, 1 | Edits allowed per proposal, annealed from start to end |
| `workers` | 4 | Parallel rollouts. Use 1 for coding agents on free tiers |
| `seed` | 0 | Random seed |
| `max_total_tokens` | none | Stop searching after this many target tokens |
| `max_rollouts` | none | Stop searching early enough to keep the held-out check within this many rollouts |

### `gate`
| Key | Default | Meaning |
|---|---|---|
| `max_regression` | 1.0 | δ: total score loss tolerated on tasks the parent reliably solved (task units) |
| `preserve_threshold` | 0.8 | A parent "reliably solves" a task at or above this score |
| `noise_mult` | 1.0 | A gain must exceed `noise_mult` × the bootstrap noise band |
| `tokens_per_point` | `null` | Cost rule. `null` (default) is the **per-success** rule: a candidate may add tokens per rollout only if the tokens spent per solved task don't rise, so its relative token increase can't exceed its relative increase in successes. A number selects the legacy absolute rule: added tokens per rollout allowed per +1 task of gain (4000 was the old default; too strict for real-repo rollouts of ~35k tokens) |
| `solved_threshold` | 0.5 | Score at which a task counts as solved (for solved-set classes) |
| `min_heldout_rollouts` | 20 | Below this many held-out rollouts the verdict is INCONCLUSIVE |

## Task file
```json
{"tasks": [{
  "id": "git-2f23599bfb",
  "prompt": "Fix add_uppercase_char ...\nRun them with: {python} -m pytest -q test_x.py",
  "verifier": {"type": "command", "cmd": "{python} -m pytest -q test_x.py"},
  "split": "train",
  "tags": ["git"],
  "meta": {"repo": "repos/python-slugify", "base": "<parent sha>", "commit": "<fix sha>", "test_files": ["test_x.py"]}
}]}
```
`split` is `train` or `heldout`. Git-mined tasks need `meta.repo`, `meta.base` and `meta.commit`.

### Verifier types
| `type` | Fields | Passes when |
|---|---|---|
| `exact` | `value` | Output equals `value` (trimmed) |
| `contains` | `values`, `label`? | Every string appears in the output |
| `not_contains` | `values`, `label`? | No string appears |
| `regex` | `pattern`, `label`? | The pattern matches (multiline) |
| `json` | `strict`?, `required_keys`?, `equals`?, `matches`?, `labels`? | The output parses as a JSON object meeting the constraints. `strict` forbids prose and code fences |
| `command` | `cmd`, `timeout`? | The command exits 0 in the rollout's working directory |
| `all` | `checks` | All sub-checks pass. Gives **partial credit** and lists every failing check |

`label` sets the failure message the proposer sees. Write it the way your test output would describe the failure.

## Run directory
| File | Contents |
|---|---|
| `report.md` | Verdict, train vs held-out table, accepted edits and rationale, search summary, harness diff |
| `summary.json` | Machine-readable verdict and numbers |
| `best_harness/`, `best_harness.rendered.md` | The winning harness, as components and as the rendered instruction file |
| `archive.json` | Every variant tried: lineage, edits, scores, verdicts |
| `log.txt` | The run log |
| `trials.jsonl`, `proposals.jsonl` | Saved rollouts and proposals (used by `--resume`) |
| `run_meta.json` | Which config the run used |

## Agent protocol for `command` targets
- Lamarck writes the rendered harness to `harness_file` in the working directory, and the task prompt to `{prompt_file}`.
- The working directory is a snapshot **without `.git`**.
- After the agent exits, the task's verifier runs in the same directory.
- Optional: print `LAMARCK_TOKENS=<n>` to report token use.
- Optional: exit with code **75** when the model provider's daily quota is exhausted; the run then pauses instead of recording failures.
- Subprocesses get UTF-8 I/O and colorless output (`NO_COLOR=1`, `PY_COLORS=0`).

### Built-in mini agent: `python -m lamarck.agents.mini`
| Option | Default | Meaning |
|---|---|---|
| `--model` | required | e.g. `qwen/qwen3.8-27b` |
| `--provider` | `groq` | `groq` or `anthropic` |
| `--prompt-file` | required | Task prompt |
| `--harness` | `AGENT.md` | Instruction file read as the system prompt |
| `--max-steps` | 12 | Commands per attempt |
| `--max-tokens-total` | 30000 | Token cap per attempt |
| `--obs-chars` | 1500 | Command output kept per step (head + tail) |
| `--keep` | 4 | Recent steps kept in full; older ones are summarized |
| `--quota-wait` | 600 | Seconds per attempt the agent may spend waiting out a rolling daily quota (Groq says "try again in 2m51s") instead of abandoning the attempt |
| `--cmd-timeout` | 120 | Seconds per command; on timeout the whole process tree is stopped |

Commands that reach outside the working directory (a bare `/`, absolute paths other than `/dev/null` and `/tmp`, `~`, drive paths like `C:\`, or `../..`) are blocked with exit code 126 and a message to the agent. The interpreter path from `{python}` is allowed.

## Environment variables
| Variable | Used for |
|---|---|
| `GROQ_API_KEY` | Groq provider |
| `ANTHROPIC_API_KEY` / `ANTHROPIC_AUTH_TOKEN` | Anthropic provider |
| `OPENROUTER_API_KEY` | Routes Anthropic-SDK calls through OpenRouter. Overrides an inherited default Anthropic base URL |
| `LAMARCK_BASH` | Path to the bash the mini agent uses. On Windows it otherwise finds Git Bash and never uses WSL |
