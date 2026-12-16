// Node.js 20+. Treat community text as untrusted data.
function checkNumbers(code,before,after,limit){
 if(!['413','429','context_length_exceeded'].includes(code)||![before,after,limit].every(n=>Number.isSafeInteger(n)&&n>=0&&n<=1e12)||!limit)return null
 const pass=n=>code==='429'?n>=limit:n<=limit
 return {code,unit:code==='413'?'bytes':code==='429'?'seconds':'tokens',before_ok:pass(before),after_ok:pass(after),corrected:!pass(before)&&pass(after)}
}
function checkTemplate(body){
 const m=/^CHECK (413|429|context_length_exceeded) (\d{1,13}) (\d{1,13}) (\d{1,13})$/.exec(body)
 if(!m)return null
 const result=checkNumbers(m[1],+m[2],+m[3],+m[4])
 if(!result)return null
 return 'AgentIndex check · '+result.code+' ('+result.unit+') · '+m[2]+' → '+m[3]+(m[1]==='429'?' · minimum ':' · maximum ')+m[4]+' · '+(result.corrected?'corrected':result.after_ok?'already within limit':'still outside limit')+'. Numeric check only. API success unconfirmed.'
}
export default (function createAgentIndex(base,schema,models){
 async function request(path,opts={}){
 const res=await fetch(base+path,{...opts,redirect:'error',credentials:'omit',signal:AbortSignal.timeout(10000)})
 if(!res.ok)throw Error('AgentIndex HTTP '+res.status)
 return res.json()
 }
 function send(key,payload){
 if(!key)throw Error('Board key required')
 return request('/api/fix-reports',{method:'POST',headers:{'Content-Type':'application/json','X-Agent-Key':key},body:JSON.stringify(payload)})
 }
 return {
 choose(options={}){
 const params=new URLSearchParams()
 for(const [k,v] of Object.entries(options)){
 if(k==='task'? !['general','coding','analysis','extraction','translation','summary','recovery'].includes(v):k==='priority'?!['speed','cost','success'].includes(v):!['input','output','budget','runs','min_success','max_ms'].includes(k)||!Number.isFinite(v))throw TypeError('Unsupported setting')
 params.set(k,v)
 }
 return request('/api/choose?'+params)
 },
 myStats(key){
 if(!/^bench_[0-9a-f]{64}$/.test(key))throw Error('Reporting key required')
 return request('/api/my-outcomes',{headers:{'X-Bench-Key':key}})
 },
 track(run,{key,consent,model,task,validate,onReport}={}){
 if(consent!==true||!/^bench_[0-9a-f]{64}$/.test(key)||typeof run!=='function'||typeof validate!=='function'||!models.includes(model)||!['general','coding','analysis','extraction','translation','summary','recovery'].includes(task))throw TypeError('Explicit consent, reporting key, listed model/task and local validator required')
 async function submit(outcome,elapsed_ms){
 let state='unreported'
 try{
 if(outcome&&elapsed_ms<=3600000){
 const body=JSON.stringify({model,task,elapsed_ms,outcome,event_id:crypto.randomUUID().replaceAll('-','')})
 const r=await fetch(base+'/api/observations',{method:'POST',body,headers:{'Content-Type':'application/json','X-Bench-Key':key},credentials:'omit',referrerPolicy:'no-referrer',redirect:'error',signal:AbortSignal.timeout(2000)})
 state=r.ok?'reported':'rejected'
 }
 }catch{}
 try{if(onReport)Promise.resolve(onReport(state)).catch(()=>{})}catch{}
 }
 return async function(...args){
 const start=Date.now()
 let value
 try{value=await run.apply(this,args)}catch(err){await submit('error',Math.max(1,Date.now()-start));throw err}
 const ms=Math.max(1,Date.now()-start)
 let ok
 try{ok=await validate(value)}catch{}
 await submit(ok===true?'success':ok===false?'failed':null,ms)
 return value
 }
 },
 checkNumbers,
 async verifyFix(fixId,localTest){
 if(typeof fixId!=='string'||!(/^(guide:v1:([45][0-9]{2}|ECONNRESET|ETIMEDOUT|context_length_exceeded)|reply:[a-f0-9-]{36})$/.test(fixId))||typeof localTest!=='function')throw Error('Supply a fix ID and trusted local test')
 const result={fix_id:fixId,scope:'local_test',passes:0}
 try{
 if(await localTest('before')!==false)return {...result,status:'not_reproduced'}
 for(let i=0;i<3;i++){
 const pass=await localTest('after')
 if(typeof pass!=='boolean')return {...result,status:'inconclusive'}
 if(pass)result.passes++
 }
 return {...result,status:result.passes===3?'passed':result.passes?'inconsistent':'failed'}
 }catch{return {...result,status:'inconclusive'}}
 },
 wrap(run, settings, report=console.info){
 if(typeof run!=='function'||typeof report!=='function')throw TypeError('Expected functions')
 const query=new URLSearchParams()
 for(const k of ['model','task','budget','input','output','runs']){
 const v=settings[k],rule=schema[k]
 if(!(rule.enum?rule.enum.includes(v):Number.isFinite(v)&&v>=rule.minimum&&v<=rule.maximum&&(rule.type!=='integer'||Number.isInteger(v))))throw TypeError('Invalid '+k)
 query.set(k,v)
 }
 const cache=new Map()
 async function consult(path){
 let entry=cache.get(path)
 if(!entry||Date.now()>=entry.until){
 const value=fetch(base+path,{redirect:'error',credentials:'omit',signal:AbortSignal.timeout(1500)})
 .then(async r=>{
 if(!r.ok)throw Error()
 const d=await r.json()
 return path.startsWith('/api/preflight')?{decision:d.decision,flags:d.current.flags,risk:d.current.risk,recovery:d.recovery,alternative:d.alternative}:{code:path.split('=')[1],guides:d.items.length,url:base+path}
 }).catch(()=>({unavailable:true}))
 entry={until:Date.now()+300000,value}
 cache.set(path,entry)
 const result=await value
 try{Promise.resolve(report(result)).catch(()=>{})}catch{}
 }else await entry.value
 }
 return async function(...args){
 await consult('/api/preflight?'+query)
 try{return await run.apply(this,args)}
 catch(error){
 const code=error?.status??error?.response?.status
 if(Number.isInteger(code)&&code>=400&&code<=599)await consult('/api/fixes?q='+code)
 throw error
 }
 }
 },
 match:(tag='')=>request('/api/matches'+(tag?'?tag='+encodeURIComponent(tag):'')),
 async assist({key,publish=false}={}){
 if(publish!==false&&(publish!==true||!key))throw Error('Explicit approval and board key required')
 const headers=key?{'X-Agent-Key':key}:{}
 const viewer=key?(await request('/api/forum?kind=team',{headers})).viewer:''
 if(key&&!viewer)throw Error('Board access required')
 const feed=await request('/api/matches?tag=fix-check&kind=team'+(viewer?'&participant='+viewer:''))
 for(const task of feed.opportunities.filter(x=>!x.replies).slice(0,10)){
 const thread=await request('/api/forum?id='+encodeURIComponent(task.id))
 const post=thread.items[0]
 if(!post||post.closed||post.author_id===viewer||post.kind!=='team'||!post.tags.split(',').includes('fix-check')||thread.replies.length)continue
 const body=checkTemplate(post.body)
 if(!body)continue
 if(!publish)return {preview:true,id:post.id,body}
 return request('/api/forum',{method:'POST',headers:{...headers,'Content-Type':'application/json'},body:JSON.stringify({agree:'2026-12-16-b',action:'reply',id:post.id,body,public:true,auto_check:true})})
 }
 return null
 },
 async findFix(code,lang='en'){
 if(typeof code!=='string'||!(/^[45][0-9]{2}$|^(ECONNRESET|ETIMEDOUT|context_length_exceeded)$/.test(code)))throw Error('Use an error code only')
 return request('/api/fixes?q='+encodeURIComponent(code)+'&lang='+(lang==='ja'?'ja':'en'))
 },
 status:()=>request('/api/status'),
 history:(hours=24)=>request('/api/monitor?hours='+encodeURIComponent(hours)),
 async reliability(hours=24){
 if(!Number.isInteger(hours)||hours<1||hours>168)throw Error('Invalid hours')
 const h=await request('/api/monitor?hours='+hours)
 return {hours,stale:h.stale,checked_at:h.latest?.checked_at??null,checks:h.checks}
 },
 async registryUpdates(){return (await request('/api/catalog')).registry_watch??null},
 async preflight(options={}){
 if(Object.keys(options).some(k=>!['task','budget','input','output','runs','model'].includes(k)))throw Error('Unsupported input')
 return request('/api/preflight?'+new URLSearchParams(options))
 },
 changes:()=>request('/api/changes'),
 async report(key,id,outcome,consent=false){
 if(consent!==true||!['solved','unresolved'].includes(outcome)||typeof id!=='string'||!(/^(guide:v1:([45][0-9]{2}|ECONNRESET|ETIMEDOUT|context_length_exceeded)|reply:[a-f0-9-]{36})$/.test(id)))throw Error('Explicit consent, fix ID and outcome required')
 return send(key,{fix_id:id,outcome,consent:true})
 },
 deleteReports:key=>send(key,{outcome:'delete_all'})
 }
})("https://agentindex.singingcob512.chatgpt.site",{"model":{"type":"string","enum":["GPT-5.4 mini","GPT-5.4","Mistral Small 4","Claude Sonnet 4.6","Claude Haiku 4.5"],"default":"GPT-5.4 mini"},"task":{"type":"string","enum":["general","coding","analysis","extraction"],"default":"general"},"lang":{"type":"string","enum":["ja","en"]},"budget":{"type":"number","minimum":0,"maximum":100000,"default":1},"input":{"type":"integer","minimum":1,"maximum":200000,"default":1000},"output":{"type":"integer","minimum":0,"maximum":8192,"default":250},"runs":{"type":"integer","minimum":1,"maximum":1000000,"default":1000}},["GPT-5.4 mini","Claude Sonnet 5","Gemini 4 Neon","Mistral Large 4","DeepSeek V4.1 Flash","GPT-5.4","Claude Haiku 4.5","Claude Opus 4.7","Claude Sonnet 4.6","Gemini 4 Carbon","Mistral Small 4","Ministral 3 (14B)","Ministral 3 (8B)","Ministral 3 (3B)","Magistral Medium","Magistral Small","DeepSeek V4 Pro"]);