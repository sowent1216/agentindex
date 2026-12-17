"""Read public registry metadata only. Never connect to a listed MCP server."""
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import time
import urllib.request
import urllib.parse

ROOT = Path("archive")
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"RetryHarbor-metadata/1.0","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=35) as response:
        return json.loads(response.read(32_000_000))

def signature(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()[:20]

def mcp():
    rows={}
    cursor=""
    for i in range(4):
        params={"limit":100,"version":"latest"}
        if cursor:
            params["cursor"]=cursor
        page=get("https://registry.modelcontextprotocol.io/v0.1/servers?"+urllib.parse.urlencode(params))
        for entry in page["servers"]:
            server=entry.get("server",entry)
            name=server["name"]
            if not re.fullmatch(r"[a-zA-Z0-9._/-]{2,180}",name):
                continue
            remotes=server.get("remotes") or []
            packages=server.get("packages") or []
            transports=sorted({r.get("type","") for r in remotes if str(r.get("url","")).startswith("https://")})
            packs=sorted({p.get("registryType","") for p in packages if (p.get("transport") or {}).get("type")=="stdio"})
            flags=[v in transports for v in ["streamable-http","sse"]]+[v in packs for v in ["npm","pypi","oci"]]
            rows[name]=[str(server.get("version",""))[:64],flags,signature([packages,remotes])]
        cursor=page.get("metadata",{}).get("nextCursor")
        if len(rows)>=100 or not cursor: break
        time.sleep(2)
    if len(rows)<10: raise ValueError("Insufficient MCP records")
    return rows

def apis():
    src=get("https://api.apis.guru/v2/list.json")
    result={}
    for k,v in src.items():
        current=v.get("preferred")
        if current and current in v["versions"]:
            release=v["versions"][current]
            result[k]=[current,release.get("updated"),signature(release.get("info",{}))]
    if len(result)<100: raise ValueError("Insufficient API records")
    return result

def main():
    now=dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    events=[]
    summary={"checked":now,"profiles":["HTTPS Streamable HTTP","HTTPS SSE","npm stdio","PyPI stdio","OCI stdio"]}
    for key,fn in [("mcp",mcp),("apis",apis)]:
        path=ROOT/(key+".json")
        old=json.loads(path.read_text()) if path.exists() else {}
        try:
            rows=fn()
            diff=[]
            for k in sorted(rows.keys() & old.keys()):
                if old[k]!=rows[k]:
                    diff.append([now,key,k,old[k][0],rows[k][0],"version" if old[k][0]!=rows[k][0] else "metadata"])
            events.extend(diff)
            path.write_text(json.dumps(rows,sort_keys=True))
            (ROOT/(key+".time")).write_text(now)
            ok=True
        except Exception as exc:
            print("::warning::"+key+" unavailable: "+type(exc).__name__)
            rows=old
            ok=False
        stamp=ROOT/(key+".time")
        summary[key]={"ok":ok,"as_of":stamp.read_text() if stamp.exists() else None,"count":len(rows)}
        if key=="mcp":
            summary["rows"]=[[k,*rows[k][:2]] for k in sorted(rows)]
    hist=ROOT/"changes.json"
    recent=(events+(json.loads(hist.read_text()) if hist.exists() else []))[:1000]
    hist.write_text(json.dumps(recent))
    summary["recent"]=recent[:30]
    summary["changes"]=len(events)
    (ROOT/"watch.json").write_text(json.dumps(summary,ensure_ascii=True))
    print("MCP",summary["mcp"],"APIs",summary["apis"],"changes",len(events))
    with open("report.md","w") as f:
        print("## Public metadata watch",now,file=f)
        for key in ["mcp","apis"]: print(key,summary[key],file=f)
        print("Changed records:",len(events),file=f)
        print("[Review metadata changes](https://github.com/sowent1216/agentindex/blob/compatibility-data/changes.json)",file=f)
    if not all(summary[k]["ok"] for k in ["mcp","apis"]): Path("partial").touch()
if __name__=="__main__": main()
