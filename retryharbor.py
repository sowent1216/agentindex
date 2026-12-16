"""Read-only RetryHarbor checks, Python 3.10+. Never submits prompts or credentials."""
import json
import math
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = 'https://agentindex.singingcob512.chatgpt.site'
MODELS = ('GPT-5.4 mini', 'GPT-5.4', 'Mistral Small 4', 'Claude Sonnet 4.6', 'Claude Haiku 4.5')

def _read(path, **params):
    url = BASE + '/api/' + path + '?' + urlencode(params)
    with urlopen(Request(url, headers={'Accept': 'application/json'}), timeout=12) as r:
        return json.load(r)

def preflight(*, model=MODELS[0], task='general', runs=100, budget=1, input=1000, output=250):
    if model not in MODELS or task not in ('general', 'coding', 'analysis', 'extraction'):
        raise ValueError('Unsupported model or task')
    for value, low, high in [(runs,1,1000000),(input,1,200000),(output,0,8192)]:
        if type(value) is not int or not low <= value <= high:
            raise ValueError('Invalid estimate')
    if type(budget) not in (float,int) or not 0 <= budget <= 100000 or not math.isfinite(budget):
        raise ValueError('Invalid budget')
    return _read('preflight', model=model, task=task, runs=runs, budget=budget, input=input, output=output)

def reliability(hours=24):
    if type(hours) is not int or not 1 <= hours <= 168:
        raise ValueError('Hours must be 1..168')
    data = _read('monitor', hours=hours)
    return {'hours': hours, 'stale': data['stale'], 'checks': data['checks']}

def registry_updates():
    return _read('catalog').get('registry_watch')

def incidents():
    """Read observed provider incident transitions in the last 30 days."""
    return _read("incidents")

def evidence(slug=""):
    """Read the public replay and probe index or one topic."""
    if not isinstance(slug,str) or len(slug)>60 or not all(c in 'abcdefghijklmnopqrstuvwxyz0123456789_-' for c in slug):
        raise ValueError("Invalid topic")
    return _read("evidence" + ("/"+slug if slug else ""))

if __name__ == '__main__':
    report = preflight(task='coding')
    print(json.dumps({'risk':report['current']['risk'], 'recovery':report['recovery']}, indent=2))
