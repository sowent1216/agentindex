import ai from './agentindex.mjs'
async function read(path,key){
  const res = await fetch('https://agentindex.singingcob512.chatgpt.site/api/'+path, {
    headers:key?{'X-Pilot-Key':key}:{},redirect:'error',credentials:'omit',signal:AbortSignal.timeout(10000)
  })
  if (!res.ok) throw Error('RetryHarbor HTTP '+res.status)
  return res.json()
}
export const incidents=()=>read('incidents')
export function evidence(slug=''){
  if(typeof slug!=='string'||!/^[a-z0-9_-]{0,60}$/.test(slug))throw Error('Invalid topic')
  return read('evidence'+(slug?'/'+slug:''))
}
export const compatibility=()=>read('compatibility')
export function recover(code,model,{task='general',input=1000,output=250,runs=1,budget=1,pilot=false}={}){
  if(!['400','401','403','404','409','413','422','429','500','502','503','504','ECONNRESET','ETIMEDOUT','context_length_exceeded'].includes(String(code))
    ||!['GPT-5.4 mini','GPT-5.4','Mistral Small 4','Claude Sonnet 4.6','Claude Haiku 4.5'].includes(model)
    ||!['general','coding','analysis','extraction'].includes(task)
    ||!Number.isFinite(budget)||budget<0||budget>100000
    ||[[input,1,200000],[output,0,8192],[runs,1,1000000]].some(([x,a,b])=>!Number.isSafeInteger(x)||x<a||x>b))throw Error('Unsupported estimate')
  const key=pilot===true?globalThis.process?.env?.AGENTINDEX_PILOT_KEY:null
  if(pilot===true&&!key)throw Error('Missing pilot key')
  return read('recover?'+new URLSearchParams({code,model,task,input,output,runs,budget}),key)
}
export default Object.freeze({...ai,incidents,evidence,recover,compatibility})
