"""Read-only recovery advice for Python 3.10+. No inference or automatic retry."""
import json
import os
from http.client import HTTPSConnection
from urllib.parse import urlencode


def recover(code, model, *, input_tokens=1000, output_tokens=250,
            runs=1, budget=1, task="general", pilot=False):
    """Pass only a supported status code, model display name and numeric estimates."""
    if str(code) not in ("400", "401", "403", "404", "409", "413", "422", "429",
                         "500", "502", "503", "504", "ECONNRESET", "ETIMEDOUT",
                         "context_length_exceeded"):
        raise ValueError("Unsupported error code")
    if model not in ("GPT-5.4 mini", "GPT-5.4", "Claude Haiku 4.5", "Claude Sonnet 4.6", "Mistral Small 4"):
        raise ValueError("Unsupported model display name")
    if task not in ("general", "coding", "analysis", "extraction"):
        raise ValueError("Unsupported task")
    for value, lo, hi in ((input_tokens, 1, 200000), (output_tokens, 0, 8192), (runs, 1, 1000000)):
        if type(value) is not int or not lo <= value <= hi:
            raise ValueError("Invalid token or run estimate")
    if type(budget) not in (float, int) or not 0 <= budget <= 100000:
        raise ValueError("Invalid remaining budget in USD")
    query = urlencode(dict(code=code, model=model, input=input_tokens, output=output_tokens,
                           runs=runs, budget=budget, task=task))
    headers = {"X-Pilot-Key": os.environ["AGENTINDEX_PILOT_KEY"]} if pilot else {}
    connection = HTTPSConnection("agentindex.singingcob512.chatgpt.site", timeout=10)
    try:
        connection.request("GET", "/api/recover?" + query, headers=headers)
        response = connection.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Recovery lookup returned HTTP {response.status}")
        return json.load(response)
    finally:
        connection.close()


if __name__ == "__main__":
    print(json.dumps(recover(429, "GPT-5.4 mini", task="coding"), indent=2))
