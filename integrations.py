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
