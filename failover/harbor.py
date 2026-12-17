"""Bounded failover for local, side-effect-free text classification. Python 3.10+."""
from dataclasses import dataclass
import hashlib
import http.client
import json
import sqlite3
import time


@dataclass(frozen=True)
class Local:
    model: str
    port: int = 11434

    def __post_init__(self):
        if not self.model.strip() or type(self.port) is not int or not 1 <= self.port <= 65535:
            raise ValueError("Specify a local model and port")


def _predict(target, text, labels, timeout):
    body = json.dumps({"model": target.model, "temperature": 0, "stream": False,
                       "max_tokens": 40, "messages": [
          {"role": "system", "content": "Return exactly one label from " + json.dumps(labels)},
          {"role": "user", "content": text}]})
    conn = http.client.HTTPConnection("127.0.0.1", target.port, timeout=timeout)
    try:
        conn.request("POST", "/v1/chat/completions", body, {"Content-Type": "application/json"})
        r = conn.getresponse()
        if r.status != 200:
            return None, "deferred" if r.getheader("Retry-After") is not None else r.status
        raw = r.read(65537)
        if len(raw) > 65536:
            return None, "invalid"
        label = json.loads(raw)["choices"][0]["message"]["content"]
        if isinstance(label, str) and label.strip() in labels:
            return label.strip(), 200
        return None, "invalid"
    except (OSError, http.client.HTTPException):
        return None, "network"
    except (IndexError, KeyError, TypeError, ValueError):
        return None, "invalid"
    finally:
        conn.close()


def classify(text, labels, primary, *, backup=None, policy="once",
             allow_repeat=False, timeout=15, checkpoint=None):
    """No automatic repeats by default. Only use trusted offline inference servers."""
    if not isinstance(text, str) or not text.strip() or len(text) > 16000:
        raise ValueError("Expected 1 to 16000 characters")
    if not isinstance(labels, (list, tuple)) or not labels or not all(
            isinstance(x, str) and x.strip() == x and x for x in labels):
        raise ValueError("Nonempty label list required")
    if not isinstance(primary, Local) or policy not in ("once", "retry", "switch"):
        raise ValueError("Unknown policy or primary")
    if policy != "once" and allow_repeat is not True:
        raise ValueError("Approve duplicate-safe local inference first")
    if policy == "switch" and (not isinstance(backup, Local) or backup == primary):
        raise ValueError("Specify a distinct approved backup")
    if not 0 < timeout <= 120:
        raise ValueError("Timeout out of range")
    key = hashlib.sha256(json.dumps(["v1",text,labels,primary.model,primary.port,
            policy, (backup.model,backup.port) if policy=="switch" else None]).encode()).hexdigest()
    db = sqlite3.connect(checkpoint) if checkpoint is not None else None
    try:
        if db is not None:
            db.execute("CREATE TABLE IF NOT EXISTS done (k TEXT PRIMARY KEY,label TEXT)")
            row = db.execute("SELECT label FROM done WHERE k=?", (key,)).fetchone()
            if row and row[0] in labels:
                return dict(label=row[0], cached=True, codes=[], switched=False)
        label, code = _predict(primary, text, labels, timeout)
        codes = [code]
        switched = False
        if policy != "once" and code in (502,503,504,"network"):
            time.sleep(1)
            switched = policy == "switch"
            label, code = _predict(backup if switched else primary, text, labels, timeout)
            codes.append(code)
        if label is not None and db is not None:
            db.execute("INSERT OR REPLACE INTO done VALUES (?,?)", (key,label))
            db.commit()
        return dict(label=label, cached=False, codes=codes, switched=switched)
    finally:
        if db is not None:
            db.close()
