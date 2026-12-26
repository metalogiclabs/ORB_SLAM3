const fs=require('fs'),assert=require('assert/strict')
const table=p=>fs.readFileSync(p,'utf8').trim().split(/\r?\n/).filter(x=>x.trim()&&!x.trim().startsWith('#')).map(x=>x.trim().split(/\s+/).map(Number))
// Reconstruct the decisions without a reference, numpy, or cached estimates.
const times=table('frames').map(row=>row[0])
const dot=(a,b)=>a.reduce((r,v,k)=>r+v*b[k],0)
const norm=a=>Math.hypot(...a)
const unit=a=>a.map(x=>x/norm(a))
const sub=(a,b)=>a.map((x,i)=>x-b[i])
function motion(a,b){
  if(!a||!b||a[7]!==b[7])return null
  let p=unit(a.slice(3,7)),q=unit(b.slice(3,7))
  if(dot(p,q)<0)q=q.map(x=>-x)
  const t=720/Math.PI*Math.atan2(norm(sub(p,q)),norm(sub(p,q.map(x=>-x))))
  return [1000*norm(sub(a.slice(0,3),b.slice(0,3))),t]
}
function samples(name){
  let k=0
  const data=table(name+'.txt')
  return times.map(t=>{
    while(k<data.length&&data[k][0]<t)k++
    if(!k||k===data.length)return null
    let a=data[k-1],b=data[k]
    if(b[0]-a[0]>.15||(name==='laser'&&a[8]!==b[8]))return null
    const sign=dot(a.slice(4,8),b.slice(4,8))<0?-1:1
    let f=(t-a[0])/(b[0]-a[0])
    return [...a.slice(1,8).map((v,i)=>v*(1-f)+f*b[i+1]*(i>=3?sign:1)),name==='laser'?a[8]:0]
  })
}
function flags(c,m){
  if(!m)return ['?','?']
  const radius=20+1000*Math.sin(Math.min(180,2+m[1])*Math.PI/360)
  return c.map((v,i)=>{
    const tol=i?5:50, r=i?2:radius, lo=m[i]-r, hi=m[i]+r
    if(lo>v+tol||hi<v-tol)return 'out'
    return lo>=v-tol&&hi<=v+tol?'in':'?'
  })
}
let w=samples('wheel'),l=samples('laser'), expected=new Map()
for(const name of ['orb','rtab']){
  let poses=new Map()
  for(let row of table(name+'.txt')){
    if(name==='orb'){
      if(row[1]!==2)continue
      row.splice(1,1)
    }
    let closest=times.reduce((k,v,i)=>Math.abs(v-row[0])<Math.abs(times[k]-row[0])?i:k,0)
    if(Math.abs(row[0]-times[closest])>.002)continue
    assert(!poses.has(closest))
    poses.set(closest,row.slice(1,8))
  }
  for(let [i,p] of poses)for(let lag of [10,30]){
    let j=i+lag
    if(!poses.has(j))continue
    let c=motion(p,poses.get(j)),A=flags(c,motion(w[i],w[j])),B=flags(c,motion(l[i],l[j]))
    expected.set([name,lag,i,j].join(),[A,B,A.map((x,k)=>x===B[k]?x:'?')])
  }
}
// Only open the forecasts after reconstruction.
for(let [index,key] of ['predictions','laser','both'].entries()){
  let keys=new Set(expected.keys())
  for(let row of JSON.parse(fs.readFileSync(key+'.json'))){
    const label=row.slice(0,4).join()
    assert(keys.delete(label))
    assert.deepEqual(row.slice(-2),expected.get(label)[index],label)
  }
  assert.equal(keys.size,0)
}
console.log('REBUILT',expected.size,'windows',expected.size*6,'decisions matched')
