const fs=require("fs"),assert=require("node:assert/strict")
const read=f=>JSON.parse(fs.readFileSync(f))
const lines=f=>fs.readFileSync(f,'utf8').trim().split(/\r?\n/).filter(l=>l.trim()&&!l.startsWith('#')).map(l=>l.trim().split(/\s+/).map(Number))
const frames=lines('raw/frames'),truth=lines('truth.txt'),cand=[]
frames.forEach(([t],i)=>truth.forEach(([s],j)=>{if(Math.abs(s-t)<.02)cand.push([Math.abs(s-t),i,j])}))
const g=new Map(),used=new Set()
for(const [,i,j] of cand.sort((a,b)=>a[0]-b[0]||a[1]-b[1]||a[2]-b[2])){
 if(!used.has(j)&&!g.has(i)){used.add(j);g.set(i,truth[j].slice(1,4))}
}
const [counts,errors]=read('audit.json'),replay={},est=read('estimates.json')
function decide(x,p){
 if(!p||Math.abs(p[0]-p[1])>20)return 'unknown'
 const a=p.map(y=>y-x)
 if(a.every(v=>v>70)||a.every(v=>v< -70))return 'alarm'
 return a.every(v=>Math.abs(v)<=30)?'inside':'unknown'
}
const gap=i=>Math.hypot(...g.get(i).map((v,j)=>v-g.get(i+10)[j]))
for(const [f,i,x,u,v,old] of read('past/decisions.json')){
 if(!g.has(i)||!g.has(i+10))continue
 const z=f=='rtab.xyz'?'rtab':'orb',d={old}
 for(const k of ['chain','flanks','inertial','shift'])d[k]=decide(x,est[i]?.[k])
 for(const k of ['flanks','inertial','shift'])d['joint_'+k]=d.chain==d[k]?d.chain:'unknown'
 d.guard=old==d.inertial?old:'unknown'
 for(const [k,r] of Object.entries(d)){
  const c=((replay[z]??={})[k]??={}),tag=r+(Math.abs(x-1000*gap(i))>50?'_bad':'_good')
  c[tag]=(c[tag]||0)+1
 }
}
assert.deepEqual(counts,replay)
for(const [k,[n,med,mean,fails]] of Object.entries(errors)){
 const a=Object.entries(est).filter(([i])=>g.has(+i)&&g.has(+i+10)).map(([i,o])=>Math.abs((o[k][0]+o[k][1])/2-1000*gap(+i))).sort((a,b)=>a-b)
 assert.equal(a.length,n);assert.equal(a.filter(v=>v>20).length,fails)
 assert(Math.abs(a.reduce((s,t)=>s+t,0)/n-mean)<1e-7)
 assert(Math.abs((a[Math.floor(n/2)]+a[Math.floor((n-1)/2)])/2-med)<1e-7)
}
console.log("RECOUNT PASS")
