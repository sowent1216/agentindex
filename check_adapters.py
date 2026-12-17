"""Run with Python 3.11+, openai-agents and langchain-core. No inference or live traffic."""
import asyncio
import json
from unittest.mock import patch
import integrations as ix

args = dict(model="GPT-5.4 mini", task="coding", input_tokens=1000, output_tokens=200,
            runs=100, budget_usd=1)
sample = dict(decision="manual_review", current=dict(model=args["model"], risk={"level":"unknown"},
              flags=["unknown_status"], target_usd=0.2), recovery={"automatic_switch":False})

async def main():
    from agents.tool_context import ToolContext
    def context(tool, data):
        return ToolContext(context=None, tool_name=tool.name, tool_call_id="test", tool_arguments=json.dumps(data))
    with patch.object(ix.ai, '_read', return_value=sample) as read:
        tools = ix.langchain_tools()
        assert len(tools) == 2
        assert json.loads(tools[0].invoke(args))["decision"]=="manual_review"
        agent_tools = ix.openai_tools()
        assert len(agent_tools) == 2
        value = await agent_tools[0].on_invoke_tool(context(agent_tools[0],args),json.dumps(args))
        assert json.loads(value)["risk"]["level"]=="unknown"
        assert read.call_count == 2
        read.return_value = {"stale":True,"checks":{}}
        assert json.loads(tools[1].invoke({"hours":24}))["stale"]
        assert json.loads(await agent_tools[1].on_invoke_tool(context(agent_tools[1],{"hours":24}),'{"hours":24}'))["stale"]
        read.side_effect = TimeoutError()
        assert json.loads(tools[0].invoke(args))["decision"]=="manual_review"

    call=dict(code="429",model=args["model"],input_tokens=1000,output_tokens=200,runs=1,budget_usd=1)
    response=dict(steps=[],retry_usd=0.01,alternative=None,decision="pause",estimate_note="estimate")
    with patch('retryharbor.recover',return_value=response):
        assert json.loads(ix.recovery_tool("langchain").invoke(call))==response
        tool=ix.recovery_tool("openai")
        assert json.loads(await tool.on_invoke_tool(context(tool,call),json.dumps(call)))==response

asyncio.run(main())
