"""Six-hour catalog sync and daily public development activity, Python 3.11+."""
import datetime as dt
import json, math, os, re, sys, time
from pathlib import Path
from urllib.request import Request, urlopen
from collections import Counter

UTC = dt.timezone.utc
now = dt.datetime.now(UTC).replace(microsecond=0)
stamp = now.isoformat()
today = stamp[:10]
root = Path('observations')
root.mkdir(exist_ok=True)
repos = ['openai/openai-python','openai/openai-node','anthropics/anthropic-sdk-python',
         'anthropics/anthropic-sdk-typescript','googleapis/python-genai','googleapis/js-genai',
         'mistralai/client-python','huggingface/transformers','langchain-ai/langchain',
         'modelcontextprotocol/python-sdk','modelcontextprotocol/typescript-sdk','ollama/ollama']
models_url = 'https://models.dev/api.json'
spec_url = 'https://api.apis.guru/v2/list.json'
sources = {}
def fetch(url):
    headers = {'User-Agent':'AgentIndex-collector/1.0 (+https://github.com/sowent1216/agentindex)'}
    if url.startswith('https://api.github.com/repos/'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urlopen(Request(url, headers=headers), timeout=25) as res:
        raw = res.read(40_000_001)
        if len(raw)>40_000_000: raise ValueError('size')
        return json.loads(raw)
def read(name, default):
    f=root/name
    return json.loads(f.read_text()) if f.exists() else default
def write(name,data):
    (root/name).write_text(json.dumps(data,ensure_ascii=False,sort_keys=True,allow_nan=False,indent=1)+'\n')
def num(v):
    return v if type(v) in (int,float) and math.isfinite(v) and 0<=v<1e12 else None
def parse(data):
    records={}
    for p,provider in data.items():
        if not isinstance(provider,dict) or len(p)>150: continue
        for mid,model in (provider.get('models') or {}).items():
            if not isinstance(model,dict) or len(mid)>300: continue
            cost=model.get('cost') or {}
            lim=model.get('limit') or {}
            records[(p,mid)]=[p,mid,num(cost.get('input')),num(cost.get('output')),num(lim.get('context')),num(lim.get('output')),str(model.get('status') or '')[:32]]
    return list(sorted(records.values()))
def price_changes(a,b):
    index={(x[0],x[1]):x for x in a}
    for row in b:
        old=index.get(tuple(row[:2]))
        if not old: continue
        for i,k in enumerate(['input','output','context','output_limit','status'],2):
            if old[i]!=row[i] and old[i] not in (None,'') and row[i] not in (None,''):
                yield [stamp,*row[:2],k,old[i],row[i]]
def get(key,url,convert,old,daily=False):
    if daily and old.get('at','')[:10]==today:
        sources[key]='cached'
        return old
    try:
        value=convert(fetch(url))
        if not value: raise ValueError('empty')
        sources[key]='ok'
        return {'at':stamp,'value':value}
    except Exception as ex:
        sources[key]='unavailable'
        print(key,type(ex).__name__,getattr(ex,'code',''))
        return old
def issues(items):
    return [[x['number'],x['created_at'][:10],x['closed_at'][:10],x.get('state_reason'),
        sorted(set(re.findall(r'(?<![0-9])(?:400|401|403|404|408|413|422|429|500|502|503|504)(?![0-9])|timeout|rate limit|context length|invalid json',x['title'].lower())))]
        for x in items if 'pull_request' not in x and x.get('closed_at')]
def registry(data):
    versions = {}
    for name, meta in data.items():
        if not re.fullmatch(r'[a-zA-Z0-9._:/-]{1,160}',name): continue
        key = meta.get('preferred')
        if not isinstance(key,str) or len(key)>100: continue
        record = meta.get('versions',{}).get(key,{})
        versions[name]=[key,str(record.get('updated') or '')[:40]]
    prior = read('versions.json',{})
    if len(versions)<max(100,len(prior)*.8): raise ValueError('incomplete registry')
    changes = read('revisions.json',[])
    new = []
    if prior:
        for name in sorted(set(prior)|set(versions)):
            a,b = prior.get(name),versions.get(name)
            if a==b: continue
            kind = 'listed' if not a else 'unlisted' if not b else 'preferred_version' if a[0]!=b[0] else 'metadata'
            new.append([stamp,name,kind,a,b])
    write('versions.json',versions)
    write('revisions.json',(new+changes)[:2000])
    return len(data)
def run():
    (root/'NOTICE.txt').write_text("Catalog source https://models.dev/api.json\nMIT License\n\nCopyright (c) 2025 models.dev\n\nPermission is hereby granted, free of charge, to any person obtaining a copy\nof this software and associated documentation files (the \"Software\"), to deal\nin the Software without restriction, including without limitation the rights\nto use, copy, modify, merge, publish, distribute, sublicense, and/or sell\ncopies of the Software, and to permit persons to whom the Software is\nfurnished to do so, subject to the following conditions:\n\nThe above copyright notice and this permission notice shall be included in all\ncopies or substantial portions of the Software.\n\nTHE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR\nIMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,\nFITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE\nAUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER\nLIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,\nOUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE\nSOFTWARE.\n")
    prev=read('summary.json',{})
    prior=read('catalog.json',[])
    def validate(d):
        rows=parse(d)
        if len(rows)<max(100,len(prior)*0.75): raise ValueError('unexpected catalog shrink')
        return rows
    catalog=get('models.dev',models_url,validate,{'value':prior,'at':prev.get('catalog_at')})
    rows=catalog['value']
    if not rows: raise RuntimeError('No catalog baseline')
    events=read('changes.json',[])
    if sources['models.dev']=='ok':
        events=(list(price_changes(prior,rows))+events)[:5000]
        write('changes.json',events)
        write('catalog.json',rows)
    specs=get('apis.guru',spec_url,registry,prev.get('specs',{}),(root/'versions.json').exists())
    archive=read('activity.json',{})
    for repo in repos:
        base='https://api.github.com/repos/'+repo
        for kind,path,fn in [('issues','/issues?state=closed&sort=updated&per_page=100',issues),
                            ('releases','/releases?per_page=50',lambda d:[[x['id'],x['published_at'][:10]] for x in d if x.get('published_at')])]:
            key=repo+':'+kind
            last=archive.get(key,{})
            rec=get(key,base+path,fn,last,True)
            if sources[key]!='cached': time.sleep(1)
            if sources[key]=='ok':
                combined={x[0]:x for x in last.get('value',[])}
                combined.update({x[0]:x for x in rec['value']})
                rec['value']=sorted(combined.values(),key=lambda x:x[2 if kind=='issues' else 1],reverse=True)[:1000]
            archive[key]=rec
    write('activity.json',archive)
    dev=[]
    labels=Counter()
    for repo in repos:
        a=archive[repo+':issues']
        b=archive[repo+':releases']
        tagged=[x for x in a.get('value',[]) if x[-1]]
        for x in tagged: labels.update(x[-1])
        dev.append({'repo':repo,'closed':len(a.get('value',[])),'tagged':len(tagged),'releases':len(b.get('value',[])),
                    'issue_at':a.get('at'),'release_at':b.get('at'),'examples':[[x[0],x[-1]] for x in tagged[:3]]})
    counts=Counter(x[0] for x in rows)
    cuts=[x for x in events if x[3] in ('input','output') and x[4]>x[5]]
    summary={'generated_at':stamp,'catalog_at':catalog['at'],'listings':len(rows),'model_ids':len(set(x[1] for x in rows)),
        'priced':sum(x[2]!=None and x[3]!=None for x in rows),'providers':len(counts),'top':counts.most_common(20),
        'registry_watch':{'tracked':len(read('versions.json',{})),'recent':read('revisions.json',[])[:20]},'specs':specs,'activity':dev,'topics':labels.most_common(),'sources':sources,
        'changes':events[:40],'drops':sorted(cuts,key=lambda x:x[5]/x[4])[:15],
        'source_urls':[models_url,spec_url],
        'scope':'Provider listings and distinct ID strings, not verified distinct models. USD per million tokens. Issues exclude pull requests. Keyword hits are not verified failures or fixes. Catalog changes start at first baseline. API specifications are not live tests.'}
    write('summary.json',summary)
    print('RESULT',len(rows),len(counts),sum(x['closed'] for x in dev),sum(x['releases'] for x in dev),sources)
    if sources['models.dev']!='ok': sys.exit(1)
if __name__=='__main__': run()
