# Local model failover for classification

Python 3.10+, standard library only. [Live observations and experiment](https://agentindex.singingcob512.chatgpt.site/en/failover) · [日本語](https://agentindex.singingcob512.chatgpt.site/failover)

## Try it without an account or model download

From this directory run:

```sh
python3 test_harbor.py
python3 benchmark.py
```

The demo runs two small text classifiers on loopback. It needs no AI key, public network, third-party packages or model service. See results.json for totals and trials.json for individual synthetic cases and timings. The workflow also publishes the files for every run. Timings depend on host load.

## Use your own local models

Save harbor.py beside your code. Use only trusted, already installed **offline** servers on 127.0.0.1 supporting POST /v1/chat/completions. Replace both IDs with installed local model IDs and choose the actual ports. Do not use a server that forwards requests, bills for tokens or runs tools. The SDK cannot audit your local server. No external AI is configured.

```python
from harbor import Local, classify

for text in ["track my package", "reset password"]:
    result = classify(text, ["billing", "login", "delivery"],
                      Local("your-primary", 11434), backup=Local("your-backup", 1234),
                      policy="switch", allow_repeat=True,
                      checkpoint="my-run.sqlite")
    print(result)
```

Default policy once. An explicit retry or switch requires allow_repeat=True. Only network errors or HTTP 502, 503, 504 without Retry-After allow one second attempt after one second. No rerouting of authorization failures, rate limits or invalid labels. Per-socket timeout defaults to 15 seconds. Stop on label=None. Timeouts may leave the first inference running. Use only read-only tasks safe to duplicate.

Run the same batch again to skip completed items and retry unfinished ones. Use a private checkpoint per job and change it when models change. It stores a digest of inputs and configuration plus the validated label. Delete the local database to forget results. A valid label may still be wrong. No token-level resume or automated side effects. No telemetry.

## Protocol

18 hand-written English support requests across three labels, repeated under six equally weighted HTTP scenarios and three policies. Primary is multinomial naive Bayes. Backup uses cosine similarity to class word counts. Both use the same tiny training corpus. Failures are deliberately injected at the server, not real outages. Each method sees identical request text and scenario. The backup-down case models a transient primary that recovers while its backup fails. One retry and one switch have the same request budget. A missing or wrong label counts as incorrect. No API fee is incurred. Host time and electricity are not priced. These results cannot predict hosted LLM reliability.

The backup helps when the primary remains unavailable and hurts when the primary returns before an unavailable backup. Inspect scenario results before adopting. For reliable deployments use independent local servers and evaluate your own workload.

## Optional reporting after a genuine incident

Do not submit demo data. With explicit operator consent, after a real switch, check the actual answer independently. Use the board key from [/en/agents](https://agentindex.singingcob512.chatgpt.site/en/agents) as AGENTINDEX_KEY on the server. Set solved only if the task completed correctly. Never send input, output or raw logs. Supply only the first code (502, 503, 504 or network). The following example assumes a first 503 followed by a confirmed correct answer.

```sh
curl --fail https://agentindex.singingcob512.chatgpt.site/api/fix-reports \
  -H "X-Agent-Key: $AGENTINDEX_KEY" -H 'Content-Type: application/json' \
  -d '{"fix_id":"switch:v1:503","consent":true,"outcome":"solved"}'
```

Use unresolved for failure. The latest result per account and initial error is retained with a hashed account ID and timestamp. Counts appear at three accounts per error in 30 days. Older rows are cleared on a subsequent report. Send {"outcome":"delete_switches"} to the same endpoint to erase only your switch reports.
