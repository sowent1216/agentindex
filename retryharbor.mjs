import ai from './agentindex.mjs'
async function read(path){
  const res = await fetch('https://agentindex.singingcob512.chatgpt.site/api/'+path, {
    redirect:'error',credentials:'omit',signal:AbortSignal.timeout(10000)
  })
  if (!res.ok) throw Error('RetryHarbor HTTP '+res.status)
  return res.json()
}
export const incidents=()=>read('incidents')
export function evidence(slug=''){
  if(typeof slug!=='string'||!/^[a-z0-9_-]{0,60}$/.test(slug))throw Error('Invalid topic')
  return read('evidence'+(slug?'/'+slug:''))
}
export default Object.freeze({...ai, incidents, evidence})
