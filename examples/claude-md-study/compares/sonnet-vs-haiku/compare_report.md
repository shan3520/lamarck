# Agent change test (agent agent_cmd): INCONCLUSIVE

**candidate** vs **base** on 40 verified tasks, 2 attempts each per version.

| Setting | Base | Candidate |
|---|---|---|
| instructions | `variants/baseline (ab809409ea8c)` | `variants/baseline (ab809409ea8c)` |
| agent agent_cmd (changed) | `claude -p --model sonnet --output-format json --permission-mode acceptEdits --allowedTools Bash PowerShell --strict-mcp-config --no-session-persistence < {prompt_file}` | `claude -p --model haiku --output-format json --permission-mode acceptEdits --allowedTools Bash PowerShell --strict-mcp-config --no-session-persistence < {prompt_file}` |
| agent harness_file | `CLAUDE.md` | `CLAUDE.md` |
| agent timeout | `3600` | `3600` |
| agent type | `command` | `command` |

| | Base | Candidate |
|---|---|---|
| Mean score | 98.8% | 100.0% |
| Full-pass rate | 98.8% | 100.0% |
| Tokens per attempt | 356,559 | 955,450 (+168%) |

**Verdict: INCONCLUSIVE.** The models answering the candidate changed between attempts (claude-haiku-5-5; claude-haiku-5-5, claude-opus-5-5): a gateway fallback? Pin one model and re-test.
With this many tasks and attempts, differences smaller than about **0.9 pts** can't be told apart from luck.
Models that answered: base claude-sonnet-5-5; candidate claude-haiku-5-5, claude-opus-5-5.

## Per task

| Task | Base | Candidate |
|---|---|---|
| git-5920f7cd81 | 2/2 | 2/2 |
| git-a1ec36bd78 | 2/2 | 2/2 |
| git-e4027f7fd7 | 2/2 | 2/2 |
| git-18ff77d0b1 | 2/2 | 2/2 |
| git-b1df3d7f1c | 2/2 | 2/2 |
| git-e48ac98aa6 | 2/2 | 2/2 |
| git-7cf61495b1 | 2/2 | 2/2 |
| git-f06a9a2a18 | 2/2 | 2/2 |
| git-de5ca0cbc4 | 2/2 | 2/2 |
| git-04ff4000e3 | 2/2 | 2/2 |
| git-a3d0351f12 | 2/2 | 2/2 |
| git-3bf1b93748 | 1/2 | 2/2 |
| git-3e1426a159 | 2/2 | 2/2 |
| git-e1835d95d9 | 2/2 | 2/2 |
| git-c22ad31a81 | 2/2 | 2/2 |
| git-5276912e88 | 2/2 | 2/2 |
| git-807559cc50 | 2/2 | 2/2 |
| git-0ac7e6f0cc | 2/2 | 2/2 |
| git-3e65b953f4 | 2/2 | 2/2 |
| git-9eb96a1835 | 2/2 | 2/2 |
| git-4d20690df7 | 2/2 | 2/2 |
| git-fb3aca757d | 2/2 | 2/2 |
| git-f9ac2e9253 | 2/2 | 2/2 |
| git-853637f7a8 | 2/2 | 2/2 |
| git-97a26a66e7 | 2/2 | 2/2 |
| git-2303b80aef | 2/2 | 2/2 |
| git-ffec11cfb7 | 2/2 | 2/2 |
| git-adea475a61 | 2/2 | 2/2 |
| git-af0d6a0c1f | 2/2 | 2/2 |
| git-5863064720 | 2/2 | 2/2 |
| git-569608e40f | 2/2 | 2/2 |
| git-d6753a9f57 | 2/2 | 2/2 |
| git-2616dec795 | 2/2 | 2/2 |
| git-862944bc38 | 2/2 | 2/2 |
| git-cfcf5d7c7c | 2/2 | 2/2 |
| git-9d624188ef | 2/2 | 2/2 |
| git-93640a7dde | 2/2 | 2/2 |
| git-588a14b897 | 2/2 | 2/2 |
| git-43d5d3331f | 2/2 | 2/2 |
| git-cee9718949 | 2/2 | 2/2 |
