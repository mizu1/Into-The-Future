const assert=require('node:assert/strict')
const {simulate,opt,fields,init,labels}=require('./engine')
const eq=(a,b)=>assert(Math.abs(a-b)<1e-7,a+' vs '+b)
let seed=55
const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
let count=0
for(let i=0;i<70;i++){
 const p=i==0?init:Object.fromEntries(Object.entries(opt).map(([k,[_,a,b]])=>[k,i===1?a:i===2?b:Math.round(a+rand()*(b-a))]))
 const mode=Object.keys(labels)[i%7]
 let a=simulate(p,mode,50)
 assert.equal(a.length,200)
 for(const [j,r] of a.entries()){
  const prev=a[j-1]
  assert(Object.keys(fields).every(k=>typeof r[k]==='number'?Number.isFinite(r[k]):(['choice','next','plan'].includes(k)?r[k] in labels:r[k]===null&&k==='review')))
  eq(r.t,j+1)
  assert.equal(r.review===null,r.t%2===1)
  eq(r.damage,prev?.alarm?12:0)
  assert.equal(r.plan,prev?prev.next:mode==='auto'?'free':mode)
  if(prev)eq(prev.offers.find(o=>o.plan===r.plan).loss,p.risk/100*r.capital*(r.visible+.35*r.P*r.M/100)/100)
  eq(r.carry-(prev?.arrears||0)+r.net,r.balance-r.arrears)
  eq((prev?.stock||0)+r.procure,r.given+r.stock+r.waste)
  eq(r.compute+r.available,p.cpu*r.energy/100)
  eq(r.employed+r.unemp,100)
  for(let k of ['D','M','R','P','visible','unemp','service','activism','growth','progress'])assert(r[k]>=0&&r[k]<=100)
  assert(r.procure<=r.available/4+.0001&&r.sales<=r.output+.0001&&r.capital>=0&&r.balance>=-p.credit)
  assert(!r.cash||!r.procure)
  assert(r.offers.every(x=>Number.isFinite(x.score)))
  count++
 }
}
const a=simulate({...init,level:5},'watch'),b=simulate({...init,level:5,cpu:10},'watch')
eq(a[0].activism,50);eq(a[0].growth,25);eq(a[0].progress,10)
eq(a[0].D,simulate(init,'free')[0].D)
assert(b[0].progress>a[0].progress && b[0].M>a[0].M);eq(a[0].D,b[0].D)
assert.deepEqual(simulate({...init,level:0},'watch').map(r=>r.D),simulate({...init,level:0},'free').map(r=>r.D))
console.log(count+' quarter tests OK')
