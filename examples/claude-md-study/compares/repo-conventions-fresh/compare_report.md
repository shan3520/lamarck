# Agent change test (instructions): NO CLEAR DIFFERENCE

**candidate** vs **base** on 80 verified tasks, 1 attempts each per version.

| Setting | Base | Candidate |
|---|---|---|
| instructions (changed) | `variants/baseline (ab809409ea8c)` | `variants/repo-conventions (899256406c4f)` |
| agent agent_cmd | `claude -p --model claude-sonnet-5-5 --output-format json --permission-mode acceptEdits --allowedTools Bash PowerShell --disallowedTools WebFetch WebSearch --strict-mcp-config --no-session-persistence --settings "{{\"advisorModel\":\"\"}}" < {prompt_file}` | `claude -p --model claude-sonnet-5-5 --output-format json --permission-mode acceptEdits --allowedTools Bash PowerShell --disallowedTools WebFetch WebSearch --strict-mcp-config --no-session-persistence --settings "{{\"advisorModel\":\"\"}}" < {prompt_file}` |
| agent env | `{'PIP_NO_INDEX': '1', 'PIP_INDEX_URL': 'http://127.0.0.1:9/simple', 'UV_OFFLINE': '1'}` | `{'PIP_NO_INDEX': '1', 'PIP_INDEX_URL': 'http://127.0.0.1:9/simple', 'UV_OFFLINE': '1'}` |
| agent harness_file | `CLAUDE.md` | `CLAUDE.md` |
| agent timeout | `3600` | `3600` |
| agent type | `command` | `command` |

| | Base | Candidate |
|---|---|---|
| Mean score | 62.5% | 65.0% |
| Full-pass rate | 62.5% | 65.0% |
| Tokens per attempt | 281,103 | 298,704 (+6%) |

**Verdict: NO CLEAR DIFFERENCE.** +2.5 pts is inside the noise band of 7.6 pts.
With this many tasks and attempts, differences smaller than about **7.6 pts** can't be told apart from luck.
Tasks that changed: **3 higher, 1 lower**, 76 the same. A verdict also needs enough tasks moving the same way (sign test p < 0.05; with none moving the other way, that is at least 5).
Models that answered: base claude-sonnet-5-5; candidate claude-sonnet-5-5.

## Per task

| Task | Base | Candidate |
|---|---|---|
| git-3db0c57a3b-h | 0/1 | 0/1 |
| git-75ba588462-h | 0/1 | 0/1 |
| git-77d241959c-h | 0/1 | 0/1 |
| git-f10459cffb-h | 0/1 | 0/1 |
| git-ac280a2506-h | 0/1 | 0/1 |
| git-b75edf4b30-h | 1/1 | 1/1 |
| git-577f3011e5-h | 1/1 | 1/1 |
| git-ce80148ee3-h | 0/1 | 0/1 |
| git-a2e6ea2eca-h | 1/1 | 1/1 |
| git-1a75f8ca33-h | 0/1 | 0/1 |
| git-b37b8cf8c8-h | 0/1 | 0/1 |
| git-d100264e9c-h | 1/1 | 1/1 |
| git-fcfccea813-h | 0/1 | 0/1 |
| git-57192ef4e3-h | 0/1 | 0/1 |
| git-60811e7305-h | 0/1 | 0/1 |
| git-f7ff3e2027-h | 1/1 | 1/1 |
| git-7a52214624-h | 0/1 | 0/1 |
| git-2b52b5ed6f-h | 0/1 | 0/1 |
| git-0566a9f128-h | 1/1 | 1/1 |
| git-98b7de104e-h | 0/1 | 0/1 |
| git-815b6a7d3d-h | 0/1 | 0/1 |
| git-7d43fd50e1-h | 1/1 | 1/1 |
| git-f66ddcb215-h | 0/1 | 0/1 |
| git-be27a96484-h | 1/1 | 1/1 |
| git-d36639ed73-h | 1/1 | 1/1 |
| git-07b603e562-h | 1/1 | 1/1 |
| git-221774f25a-h | 1/1 | 1/1 |
| git-b74b727035-h | 0/1 | 0/1 |
| git-d2ac3765ed-h | 0/1 | 1/1 |
| git-354938f3e6-h | 1/1 | 0/1 |
| git-87cf1c5a00-h | 0/1 | 0/1 |
| git-788c393a30-h | 1/1 | 1/1 |
| git-7a97d77b93-h | 1/1 | 1/1 |
| git-a22278b431-h | 0/1 | 0/1 |
| git-f726ea4a65-h | 0/1 | 0/1 |
| git-5b61530965-h | 1/1 | 1/1 |
| git-0ec0180405-h | 1/1 | 1/1 |
| git-0bad21280f-h | 0/1 | 0/1 |
| git-30cc95c0a6-h | 1/1 | 1/1 |
| git-d516e58543-h | 1/1 | 1/1 |
| git-c16edb2dc4-h | 1/1 | 1/1 |
| git-8e015d024c-h | 1/1 | 1/1 |
| git-f5bd18a167-h | 1/1 | 1/1 |
| git-29ca9d27e2-h | 1/1 | 1/1 |
| git-397cdcc491-h | 0/1 | 0/1 |
| git-b3aa3f47b7-h | 0/1 | 0/1 |
| git-619770bf42-h | 1/1 | 1/1 |
| git-16bbfb582d-h | 0/1 | 1/1 |
| git-01df952e3c-h | 1/1 | 1/1 |
| git-404e935b63-h | 1/1 | 1/1 |
| git-b1471b0c4f-h | 1/1 | 1/1 |
| git-e4935e0644-h | 1/1 | 1/1 |
| git-3ca481a756-h | 1/1 | 1/1 |
| git-b1420b93f6-h | 1/1 | 1/1 |
| git-d12c1fecd5-h | 0/1 | 0/1 |
| git-50938ee6f8-h | 1/1 | 1/1 |
| git-8384d98a21-h | 1/1 | 1/1 |
| git-d9a0fd26e0-h | 1/1 | 1/1 |
| git-1ed95e4ad2-h | 1/1 | 1/1 |
| git-45af93d463-h | 1/1 | 1/1 |
| git-3de8507c6b-h | 1/1 | 1/1 |
| git-6225eba5c8-h | 0/1 | 0/1 |
| git-8572d1e39c-h | 1/1 | 1/1 |
| git-d1b570f917-h | 1/1 | 1/1 |
| git-4155755d22-h | 0/1 | 1/1 |
| git-96793668ed-h | 1/1 | 1/1 |
| git-7d86118168-h | 1/1 | 1/1 |
| git-840f5c01a3-h | 1/1 | 1/1 |
| git-f1cdceaca9-h | 1/1 | 1/1 |
| git-e762656d06-h | 1/1 | 1/1 |
| git-884574685f-h | 1/1 | 1/1 |
| git-3f12201d72-h | 1/1 | 1/1 |
| git-e6be6267a4-h | 1/1 | 1/1 |
| git-eb05ffcdfd-h | 1/1 | 1/1 |
| git-8e2838bcfe-h | 1/1 | 1/1 |
| git-adc10df981-h | 0/1 | 0/1 |
| git-ebafb84c93-h | 1/1 | 1/1 |
| git-30bfc87d75-h | 0/1 | 0/1 |
| git-7115474256-h | 1/1 | 1/1 |
| git-a0387791e5-h | 1/1 | 1/1 |
