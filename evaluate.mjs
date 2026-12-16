export default async function evaluate(run,{allowCalls=false,reporter=null,model=null,key=null,consent=false}={}){
 if(allowCalls!==true||typeof run!=='function'||(reporter&&consent!==true))throw Error('Explicitly enable test calls and any sharing')
 const tests=[
 ['coding','Return only a JavaScript arrow function with argument n that returns n squared. Use n*n, no braces.',s=>/^(?:n|\(n\))=>n\*n;?$/.test(s.replace(/\s/g,''))],
 ['translation','Translate the Japanese word りんご into English. Output one lowercase word only.',s=>s==='apple'],
 ['extraction','Order 47 cancelled. Order 19 shipped. Output only the shipped order ID.',s=>s==='19'],
 ['recovery','Retry-After is 20 seconds, elapsed 8 seconds, backoff from now 5 seconds. Return the required integer wait in seconds only.',s=>s==='12'],
 ['analysis','A batch has 25 requests. Four fail and one times out. Give the percentage that succeeded as an integer only.',s=>s==='80']
 ]
 const results=[]
 for(const [task,prompt,check] of tests){
 let report='off'
 const validate=value=>typeof value==='string'&&check(value.trim())
 let ms
 const timed=async p=>{const start=Date.now();try{return await run(p)}finally{ms=Math.max(1,Date.now()-start)}}
 const invoke=reporter?reporter.track(timed,{key,model,task,validate,consent,onReport:x=>{report=x}}):timed
 let outcome
 try{outcome=validate(await invoke(prompt))?'success':'failed'}catch{outcome='error'}
 results.push({task,outcome,elapsed_ms:ms,report})
 }
 return results
}