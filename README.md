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
