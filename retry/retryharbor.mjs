// Node 20+. Only pass a trusted, fixed public URL you know is free to repeat.
export function retryDelay(status, header, now=Date.now()) {
  if (![429,502,503,504].includes(status)) return null
  if (header == null) return status===429 ? null : 1000
  const s=header.trim()
  const ms=/^\d+$/.test(s) ? Number(s)*1000 :
    /^[A-Z][a-z]{2}, \d\d [A-Z][a-z]{2} \d{4} \d\d:\d\d:\d\d GMT$/.test(s) ? Date.parse(s)-now : NaN
  return Number.isFinite(ms) && ms<=5000 ? Math.max(1000,ms) : null
}
export async function readJSON(url,{freeToRepeat=false, validate=()=>true}={}) {
  const u=new URL(url)
  if(u.protocol!=='https:'||u.username||u.password||u.hash) throw Error('Public HTTPS URL required')
  const codes=[]
  for(let i=0;i<2;i++){
    let r
    try {
      r=await fetch(u.href,{method:'GET',redirect:'error',credentials:'omit',
        headers:{Accept:'application/json'},signal:AbortSignal.timeout(4500)})
    } catch {return {ok:false,codes:[...codes,null],reason:'network'}}
    codes.push(r.status)
    if(r.ok){
      let data
      try {data=await r.json()} catch {return {ok:false,codes,reason:'invalid_json'}}
      return await validate(data)===true ? {ok:true,codes,data} : {ok:false,codes,reason:'invalid_data'}
    }
    const after=r.headers.get('Retry-After')
    if(r.body) await r.body.cancel().catch(()=>{})
    const delay=retryDelay(r.status,after)
    if(i||freeToRepeat!==true||delay===null) return {ok:false,codes,reason:'http',after}
    await new Promise(resolve=>setTimeout(resolve,delay))
  }
}
