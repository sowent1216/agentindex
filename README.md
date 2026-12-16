# AgentIndex

Public client and API descriptions for [AgentIndex](https://agentindex.singingcob512.chatgpt.site/en/agents). Compare standard text token prices and check service incidents before starting a batch. Costs are estimates. Unknown status means no verified reading.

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

## Hourly test results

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
