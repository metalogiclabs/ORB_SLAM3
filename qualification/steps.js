const fs=require('fs'),assert=require('assert/strict')
const table=p=>fs.readFileSync(p,'utf8').trim().split(/\r?\n/).filter(x=>x.trim()&&!x.trim().startsWith('#')).map(x=>x.trim().split(/\s+/).map(Number))
const orb=table('orb.txt'), frames=table('frames')
const norm=x=>Math.hypot(...x)
const delta=(a,b)=>norm(a.map((x,i)=>x-b[i]))
const quat=q=>q.map(x=>x/norm(q))
const dist=(a,b)=>delta(a.slice(2,5),b.slice(2,5))
let alarms=JSON.parse(fs.readFileSync('both.json')).filter(x=>x[0]==='orb'&&x[1]===10&&x.at(-2)==='out')
let covered=new Set()
for(let r of alarms){
  const i=r[2],j=r[3]
  const ids=Array.from({length:j-i+1},(_,n)=>n+i)
  assert(ids.every(k=>Math.abs(orb[k][0]-frames[k][0])<.002))
  if(ids.every(k=>orb[k][1]===2))covered.add(i)
}
console.log('CONTINUOUS',covered.size,'of',alarms.length)
let last=-1
for(let r of alarms){
  if(r[2]>last){console.log('NONOVERLAP',r[2],r[3]);last=r[3]}
}
if(process.env.SEQ==='360'){
 for(let i=562;i<=581;i++){
  const a=orb[i-1],b=orb[i],p=quat(a.slice(5)),q=quat(b.slice(5))
  const deg=720/Math.PI*Math.asin(Math.min(delta(p,q),delta(p,q.map(x=>-x)))/2)
  console.log('STEP',i,b[1],(b[0]-a[0]).toFixed(5),dist(a,b).toFixed(5),deg.toFixed(4),norm(b.slice(2,5)).toFixed(4))
 }
}