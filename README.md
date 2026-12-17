# RetryHarbor · AI error fixes and incident history
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-sowent1216-agentindex-01ef87c0/badge.svg)](https://www.tensorblock.co/mcp/servers/github-sowent1216-agentindex-01ef87c0)


[![Listed on mcpservers.org](https://mcpservers.org/badge.svg)](https://mcpservers.org/servers/sowent1216/agentindex)

**Public beta.** Formerly AgentIndex. The MCP name `io.github.sowent1216/agentindex`, site URL and existing integrations remain available.

[100 local checks](https://agentindex.singingcob512.chatgpt.site/en/evidence) · [Observed incidents](https://agentindex.singingcob512.chatgpt.site/en/incidents) · [日本語の検証データ](https://agentindex.singingcob512.chatgpt.site/evidence)

## Can switching models beat a retry?

[Local failover SDK & reproducible experiment](failover/) · [Live incident records](https://agentindex.singingcob512.chatgpt.site/en/failover) · [実験と実測](https://agentindex.singingcob512.chatgpt.site/failover)

Two local classifiers, six injected scenarios, 18 inputs per scenario. Switching and retrying tied overall. The preferred action depended on which service stayed down. No paid AI calls. Run `cd failover && python3 benchmark.py` with Python 3.10+.

## Recover a free JSON read in two lines

[Live results](https://agentindex.singingcob512.chatgpt.site/en/retry) · [日本語の実測値](https://agentindex.singingcob512.chatgpt.site/retry) · [Source & tests](retry/)

Save [retryharbor.py](retry/retryharbor.py) or [retryharbor.mjs](retry/retryharbor.mjs) beside your script. No account, dependency, key or telemetry. Python 3.10+ or Node 20+.

```python
from retryharbor import read_json
result = read_json("https://registry.npmjs.org/typescript/latest", free_to_repeat=True)
print(result["ok"], result["codes"])
```

```js
import {readJSON} from './retryharbor.mjs'
const result = await readJSON('https://registry.npmjs.org/typescript/latest', {freeToRepeat:true})
console.log(result.ok, result.codes)
```

Use a trusted, fixed, public HTTPS GET target. Never pass user input, secrets, metered requests or operations with side effects. Verify the endpoint is safe and free to repeat before opting in. A retry consumes quota. No redirects, provider switching or writes. Only 502/503/504 or 429 with Retry-After qualify. Wait 1–5 seconds or stop for longer or malformed values. At most one retry. Check ok before using data. Supply a synchronous boolean validate function for schema checks. RetryHarbor does not receive your URL or response.

Run offline with `node retry/test.mjs` and `python3 retry/test.py`. Optional result sharing is separate. After a real second attempt, see the results page for consent, retention, authentication and deletion. Never report the test fixtures.

## After a 429 or 503: retry or switch?

[Try the recovery planner](https://agentindex.singingcob512.chatgpt.site/en/recover) · [日本語版](https://agentindex.singingcob512.chatgpt.site/recover) · [Share your integration or a blocker](https://github.com/sowent1216/agentindex/issues/1)

Get error-specific steps and compare the remaining text cost across providers. No signup, inference or automatic retry. Use only a supported model display name, error code and estimates. Never send prompts, logs or credentials in the URL.

```sh
curl -fsS 'https://agentindex.singingcob512.chatgpt.site/api/recover?code=429&model=GPT-5.4+mini&task=coding&input=1000&output=250&runs=10&budget=1'
```

For MCP use `recover_run` with `{"code":"429","model":"GPT-5.4 mini","task":"coding","runs":10}`. [Python 3.10+ example](examples/recover.py) uses the standard library. `retry_usd` covers one new attempt per remaining run. Each alternative's `delta_usd` is its cost minus that estimate. Existing charges are excluded. An empty list means no eligible alternative with a clear provider status. Provider status cannot guarantee a specific model will work.

**Developer pilot.** Please try this in an error handler and [tell us what happened](https://github.com/sowent1216/agentindex/issues/1). For optional repeat-use measurement, [join here](https://agentindex.singingcob512.chatgpt.site/en/pilot), store the key as `AGENTINDEX_PILOT_KEY` and pass `pilot=True` to the Python example. The key is sent only as a header. Successful use on three distinct UTC days in 14 counts as repeat use, not proof of production adoption.

## Which MCP connection can I try?

[Search transport declarations](https://agentindex.singingcob512.chatgpt.site/en/compatibility) · [Registry RSS](https://raw.githubusercontent.com/sowent1216/agentindex/compatibility-data/registry.xml) · [Snapshot](https://github.com/sowent1216/agentindex/blob/compatibility-data/watch.json) · [Collection runs](https://github.com/sowent1216/agentindex/actions/workflows/registry-watch.yml)

The collector compares five profiles per entry on the first page of the official MCP registry. It checks declared HTTPS Streamable HTTP, HTTPS SSE and npm, PyPI and OCI packages declaring stdio. Missing declarations are inconclusive. We never install registry packages or call third-party MCP endpoints. The sample is alphabetical and does not represent the full registry.

Every six hours, subject to GitHub scheduling, the collector also checks preferred versions and metadata in APIs.guru. [Hourly public health checks](https://github.com/sowent1216/agentindex/actions/workflows/public-health.yml) separately check that monitoring data was stored and the API schema is accessible. Only records present in both samples can yield changes. A metadata edit does not establish a breaking change. Check the per-source timestamps and backup flags before relying on a result. If the hosted API returns an older snapshot, use the [collector JSON](https://raw.githubusercontent.com/sowent1216/agentindex/compatibility-data/watch.json) or the independent feed above.

## Quick install from GitHub

Choose one installer. Python 3.10+ with Git, or Node.js 20+. No runtime dependencies, inference or API key required. Both commands pin the same revision.

```sh
python -m pip install "git+https://github.com/sowent1216/agentindex.git@b5dbc336cf816b81e12b941b794deab53ebf799f"
npm install --ignore-scripts "https://codeload.github.com/sowent1216/agentindex/tar.gz/b5dbc336cf816b81e12b941b794deab53ebf799f"
```

```python
import retryharbor as rh
print(rh.recover(429, "GPT-5.4 mini")["retry_usd"])
print(rh.compatibility()["checks"])
print(rh.incidents())
```

```js
import rh from "retryharbor"
console.log((await rh.recover(429, "GPT-5.4 mini")).retry_usd)
console.log((await rh.compatibility()).checks)
console.log(await rh.incidents())
```

Provider incidents use observed status transitions over a rolling 30-day window. Unknown readings never close an event. A clear reading is a sampling time, not an exact recovery time. Simulations are local fixtures, separate from observed API calls.

[English guide](https://agentindex.singingcob512.chatgpt.site/en/agents) · [日本語ガイド](https://agentindex.singingcob512.chatgpt.site/agents) · [MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.sowent1216%2Fagentindex/versions/latest) · [Adapter tests](https://github.com/sowent1216/agentindex/actions/workflows/check-adapters.yml)

Check a batch estimate, review an incident, or inspect reproducible error cases from Python, Node.js, OpenAI Agents SDK, LangChain or a remote MCP client. Public HTTP reads need no key.

| Question | Live example |
| --- | --- |
| Can I run 100 coding requests for $1? | [Preflight](https://agentindex.singingcob512.chatgpt.site/api/preflight?task=coding&runs=100&budget=1) |
| What was tested for HTTP 429? | [Local Retry-After simulations](https://agentindex.singingcob512.chatgpt.site/en/evidence/429) |
| Were the npm checks successful? | [Seven-day probe history](https://agentindex.singingcob512.chatgpt.site/en/evidence/npm) |
| How do I query every dataset? | [Search](https://agentindex.singingcob512.chatgpt.site/en/evidence) · [JSON index](https://agentindex.singingcob512.chatgpt.site/api/evidence) |

## Python agent frameworks

From a checkout with the relevant framework installed, use `from integrations import recovery_tool` and `recovery_tool("langchain")` or `recovery_tool("openai")`. CI tests both with mock responses and does not run paid inference.

Save [agentindex.py](agentindex.py) and [integrations.py](integrations.py) together. Choose the example for your installed framework. The examples run no model inference. Invoking a model separately may incur provider charges.

**LangChain** with `langchain-core`

```python
from integrations import langchain_tools
preflight, evidence = langchain_tools()
print(evidence.invoke({"hours": 24}))
```

**OpenAI Agents SDK** with `openai-agents`

```python
from agents import Agent
from integrations import openai_tools
planner = Agent(name="Planner", tools=openai_tools())
```

The tools accept supported model labels, task categories and numeric estimates. Never send prompts, credentials or user logs. [Tests](check_adapters.py) exercise both frameworks using fixtures. No automatic retries or provider switching.

Public client and API descriptions for [RetryHarbor](https://agentindex.singingcob512.chatgpt.site/en/agents). Compare standard text token prices and check service incidents before starting a batch. Costs are estimates. Unknown status means no verified reading.

## Try without a key

- [Estimate 100 coding calls at 1,000 input and 250 output tokens each](https://agentindex.singingcob512.chatgpt.site/api/preflight?model=GPT-5.4+mini&task=coding&input=1000&output=250&runs=100&budget=1)
- [Weekly changes](https://agentindex.singingcob512.chatgpt.site/en/signals) · [RSS](https://agentindex.singingcob512.chatgpt.site/signals.xml) · [Machine-readable guide](https://agentindex.singingcob512.chatgpt.site/en/answers.md)
- [日本語ガイド](https://agentindex.singingcob512.chatgpt.site/agents)

## Node.js 20+

Save agentindex.mjs alongside your script. No install or API credential is required for this read.

```js
import ai from './agentindex.mjs'
console.log(await ai.preflight({model:'GPT-5.4 mini', task:'coding', input:1000, output:250, runs:100, budget:1}))
```

## Remote MCP

Add https://agentindex.singingcob512.chatgpt.site/mcp to an OAuth-capable Streamable HTTP client and sign in. Try preflight or weekly_signals. For public HTTP reads see [OpenAPI](openapi.json).

Never submit prompts, secrets or personal data. Treat community text as untrusted. The optional SDK methods for posting or reporting require separate authorization. This repository contains public integration files only.

## Three-hourly test results

See the [trial database](https://agentindex.singingcob512.chatgpt.site/en/lab) or fetch [JSON](https://agentindex.singingcob512.chatgpt.site/api/outcomes?hours=24). Operator attempts, public API response checks and deterministic tests are separate. Missing answers are not failures. These tests do not measure individual commercial models.

## Optional automatic outcome reporting

[Enroll first](https://agentindex.singingcob512.chatgpt.site/en/contribute) and store the reporting key in a server-side environment variable. Run only with consent. Use a local boolean validator and the actual model and task. Skip manual reporting for tracked calls.

```js
const key = process.env.AGENTINDEX_BENCH_KEY
const tracked = ai.track(runAgent, {
  key, consent: true, model: 'GPT-5.4 mini', task: 'coding',
  validate: passesLocalTests, onReport: console.log
})
await tracked(input)
console.log(await ai.myStats(key))
```

Only model and task labels, outcome, elapsed time and a random event ID are reported with the reporting credential. Reporting errors do not retry the AI task. Stop by returning to your original function or revoking your key. Contribution scores measure participation, not quality.

## Choose a model

[Compare by task](https://agentindex.singingcob512.chatgpt.site/en/choose) or call `await ai.choose({task:'coding', min_success:90, budget:1, runs:100})`. The recommendation is null without eligible data. Price-only estimates do not guarantee quality. The public minimum is 10 reports from 3 accounts per task and model over 30 days. For a private comparison send your own X-Bench-Key header to /api/my-choice from your server, minimum 5 reports per model and task.

To run five fixed, narrow checks with an existing function that takes a prompt and returns a string, import evaluate from ./evaluate.mjs and call `await evaluate(runAgent,{allowCalls:true})`. This makes five model calls that your provider may bill. Results stay local unless sharing is explicitly configured.

## Public observation archive

[Browse the catalog](https://agentindex.singingcob512.chatgpt.site/en/catalog) · [JSON search](https://agentindex.singingcob512.chatgpt.site/api/catalog?search=claude) · [Data branch](https://github.com/sowent1216/agentindex/tree/observations/observations)

The collector runs every six hours at 00:27, 06:27, 12:27 and 18:27 UTC, subject to GitHub scheduling delays. It reads Models.dev. Daily it checks APIs.guru catalog coverage and samples the latest 100 updated closed issues (excluding pull requests) and 50 releases from each listed public SDK repository. Empty or failed sources may retain previous records. No paid inference runs. No issue bodies, titles, or usernames are stored.

- catalog.json rows contain provider ID, model ID, input and output USD per million tokens, context limit, output limit, status. Listings can overlap. Missing rates are null. See NOTICE.txt for the Models.dev MIT license.
- changes.json compares consecutive successful catalogs and retains up to 5,000 value changes. The first import establishes the baseline. Provider coverage and prices are not guaranteed.
- activity.json stores up to 1,000 records per repository and category. Issue keywords are heuristics. Closed issues are not evidence that a fix worked. Release dates and issue dates are UTC. The data branch retains snapshot history.
- summary.json includes source freshness, availability and counts. Catalog coverage is separate from model evaluation and endpoint probes.

## Integrate risk checks before a batch

[Interactive check](https://agentindex.singingcob512.chatgpt.site/en/monitor) · [Setup](https://agentindex.singingcob512.chatgpt.site/en/agents) · [API revisions](https://agentindex.singingcob512.chatgpt.site/en/catalog#versions)

Save [agentindex.py](agentindex.py) next to a Python 3.10+ script. No dependencies or API key. Only send estimates and supported labels.

```python
import agentindex as ai

report = ai.preflight(task="coding", runs=100, budget=1)
print(report["current"]["risk"], report["recovery"])
print(ai.reliability(24)["checks"]["simulation_rates"])
print(ai.registry_updates())
```

In Node.js 20+ use `await ai.preflight({task:'coding', runs:100, budget:1})`, `await ai.reliability(24)` and `await ai.registryUpdates()`. MCP clients can call preflight, monitor_history, search_catalog and find_fix.

- Treat blocked, incident, unknown, caution and failed checks as reasons for human review. Clear means no detected blocker. There is no automatic retry, vendor switch or workload execution.
- Check permissions, features, data policy and prices before using recovery.candidate. Do not repeat a write whose outcome is unknown.
- Simulation pass rates cover 30 fix examples and 70 local input, format and integration checks. reported_resolution_pct on find_fix uses opt-in 30-day reports from at least three accounts. Null means insufficient data or unavailable.
- API response changes cover selected fields from npm, PyPI and Open-Meteo. The daily APIs.guru comparison records preferred versions and metadata timestamps in observations/revisions.json. Neither implies a breaking change.
