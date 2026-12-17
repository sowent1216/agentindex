"""Two real toy classifiers on loopback. All server failures are injected."""
import json, math, re, time, threading, tempfile
from collections import Counter
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from harbor import Local, classify

TRAIN = {
 "billing": "payment failed invoice request duplicate charge refund payment card bill receipt credit card refund payment",
 "login": "reset password account locked verification code password login email login sign in account unlock",
 "delivery": "parcel tracking delayed shipping order delivery tracking package address shipment delivery order late"
}
TEST = {
 "billing": ["refund my order","payment card failed","need invoice copy","charged twice for delivery","email my receipt","refund for late delivery"],
 "login": ["forgot password","reset verification code","unlock my account","login failed again","sign in with email","my code expired"],
 "delivery": ["tracking my order","parcel arrived late","update address","delayed shipment","my package is missing","delivery to billing address"]
}
LABELS = list(TRAIN)
def words(s):
    return Counter(re.findall('[a-z]+',s.lower()))

counts = {k:words(v) for k,v in TRAIN.items()}
vocab = set().union(*counts.values())

def predict(text, model):
    x = words(text)
    def score(k):
        c = counts[k]
        if model == 'nb':
            return sum(n*math.log((c[w]+1)/(sum(c.values())+len(vocab))) for w,n in x.items() if w in vocab)
        return sum(n*c[w] for w,n in x.items())/math.sqrt(sum(v*v for v in c.values()))
    return max(LABELS,key=score)

SCENES = {"healthy":(200,200,200),"transient":(503,200,200),
          "primary_down":(503,503,200),"both_down":(503,503,503),
          "backup_down":(503,200,503),"unauthorized":(401,401,200)}
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        model = data['model']
        i = 2 if model=='cosine' else min(self.server.calls,1)
        self.server.calls += 1
        status = self.server.scene[i]
        if status!=200:
            self.send_error(status)
            return
        pred = predict(data['messages'][-1]['content'],model)
        raw = json.dumps({"choices":[{"message":{"content":pred}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

def main():
    import concurrent.futures
    def case(args):
        scene,policy,label,text = args
        with HTTPServer(("127.0.0.1",0),Handler) as server:
            server.scene,server.calls=SCENES[scene],0
            thread=threading.Thread(target=server.serve_forever,kwargs={'poll_interval':0.01},daemon=True)
            thread.start()
            try:
                t=time.monotonic()
                r=classify(text,LABELS,Local('nb',server.server_port),
                    backup=Local('cosine',server.server_port),policy=policy,allow_repeat=True)
                assert len(r['codes']) == server.calls <= 2
                return dict(scene=scene,policy=policy,input=text,expected=label,**r,
                            elapsed_ms=round(1000*(time.monotonic()-t)))
            finally:
                server.shutdown()
                thread.join()
    jobs=[(s,p,k,x) for s in SCENES for p in ('once','retry','switch') for k,v in TEST.items() for x in v]
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        rows=list(pool.map(case,jobs))
    def metrics(rs):
        return dict(tasks=len(rs),valid=sum(r['label'] is not None for r in rs),
            correct=sum(r['label']==r['expected'] for r in rs),
            calls=sum(len(r['codes']) for r in rs),fee_usd=0)
    def summary(rs):
        return {p:metrics([r for r in rs if r['policy']==p]) for p in ('once','retry','switch')}
    out=dict(scope="Injected HTTP failures, local classifiers, equally weighted scenarios. API fees only.",
             totals=summary(rows),scenarios={s:summary([r for r in rows if r['scene']==s]) for s in SCENES})
    print(json.dumps(out,indent=2))
    Path('results.json').write_text(json.dumps(out,indent=2)+'\n')
    Path('trials.json').write_text(json.dumps(rows,indent=2)+'\n')
    assert out['scenarios']['primary_down']['switch']['valid']==18
    assert out['scenarios']['backup_down']['retry']['valid']==18
    assert out['scenarios']['unauthorized']['switch']['calls']==18
    assert out['scenarios']['both_down']['switch']['valid']==0

if __name__=='__main__':
    main()
