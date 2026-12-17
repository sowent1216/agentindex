"""AgentIndex tools for existing Python agents. No inference or credentials."""
from typing import Literal
import json
import agentindex as ai


def agentindex_preflight(
    model: Literal["GPT-5.4 mini", "GPT-5.4", "Mistral Small 4", "Claude Sonnet 4.6", "Claude Haiku 4.5"],
    task: Literal["general", "coding", "analysis", "extraction"],
    input_tokens: int, output_tokens: int, runs: int, budget_usd: float,
) -> str:
    """Check estimated text cost, provider incidents and risks before a batch.
    Send numeric estimates only. Never switch providers or retry writes automatically.
    """
    try:
        d = ai.preflight(model=model, task=task, input=input_tokens, output=output_tokens,
                         runs=runs, budget=budget_usd)
        current = d["current"]
        return json.dumps({"decision": d["decision"], "model": current["model"],
                           "risk": current["risk"], "flags": current["flags"],
                           "estimated_usd": current["target_usd"], "recovery": d["recovery"]})
    except (OSError, ValueError, KeyError, TypeError):
        return json.dumps({"decision": "manual_review", "reason": "invalid_estimate_or_unavailable"})


def agentindex_evidence(hours: int) -> str:
    """Read local fix replay rates and API field changes over 1–168 hours.
    These simulations do not measure user success or a model's probability of success.
    """
    try:
        return json.dumps(ai.reliability(hours))
    except (OSError, ValueError, KeyError, TypeError):
        return json.dumps({"unavailable": True})


def openai_tools():
    from agents import function_tool
    return [function_tool(agentindex_preflight), function_tool(agentindex_evidence)]


def langchain_tools():
    from langchain_core.tools import tool
    return [tool(agentindex_preflight), tool(agentindex_evidence)]

def recovery_advice(code: str, model: str, input_tokens: int, output_tokens: int, runs: int, budget_usd: float) -> str:
    """Compare retry and fallback costs for an API error. Never send logs or prompts. Does not retry."""
    import retryharbor as rh
    try:
        d=rh.recover(code,model,input_tokens=input_tokens,output_tokens=output_tokens,runs=runs,budget=budget_usd)
        return json.dumps({k:d[k] for k in ('steps','retry_usd','alternative','decision','estimate_note')})
    except (OSError,RuntimeError,KeyError,ValueError,TypeError):
        return json.dumps({"decision":"manual_review"})

def recovery_tool(framework):
    """Optional recovery tool. Existing preflight lists remain unchanged."""
    if framework=='langchain':
        from langchain_core.tools import tool
        return tool(recovery_advice)
    if framework=='openai':
        from agents import function_tool
        return function_tool(recovery_advice)
    raise ValueError("Use langchain or openai")
