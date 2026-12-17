import {readJSON,retryDelay} from './retryharbor.mjs'
import assert from 'node:assert/strict'
assert.equal(retryDelay(429,null),null)
assert.equal(retryDelay(429,'Thu, 01 Jan 1970 00:00:03 GMT',0),3000)
assert.equal(retryDelay(503,'bad'),null)
for(const [sequence,after,count,ok,allow=true] of [
 [[503,200],null,2,true],[[502,502],null,2,false],[[429,200],'1',2,true],
 [[429],'120',1,false],[[401],null,1,false],[[503],null,1,false,false],[[200],null,1,true]
]){
 let i=0
 globalThis.fetch=async(url,opt)=>{
  assert.equal(opt.method,'GET');assert.equal(opt.redirect,'error')
  return Response.json({test:true},{status:sequence[i++],headers:after?{'Retry-After':after}:{}})
 }
 const result=await readJSON('https://example.org',{freeToRepeat:allow})
 assert.equal(i,count);assert.equal(result.ok,ok);assert.deepEqual(result.codes,sequence)
}
console.log('Node retry checks passed')
