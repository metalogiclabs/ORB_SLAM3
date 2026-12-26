const fs=require('fs'),assert=require('node:assert/strict')
const json=f=>JSON.parse(fs.readFileSync(f))
const rows=f=>fs.readFileSync(f,'utf8').trim().split(/\r?\n/).filter(l=>l.trim()&&!l.startsWith('#')).map(l=>l.trim().split(/\s+/).map(Number))
const a=rows('frames'),b=rows('reference.txt'),pairs=[]
a.forEach(([x],i)=>b.forEach(([y],j)=>{if(Math.abs(x-y)<.02)pairs.push([Math.abs(x-y),i,j])}))
const g=new Map(),used=new Set()
for(const [,i,j] of pairs.sort((x,y)=>x[0]-y[0]||x[1]-y[1]||x[2]-y[2]))if(!used.has(j)&&!g.has(i)){
 g.set(i,b[j].slice(1,4));used.add(j)
}
const est=json('estimates.json'),motion=rows('motion.txt'),ref=json('acquired.json')
function vote(x,p){
 if(!p||Math.min(...p)<0||Math.abs(p[0]-p[1])>20)return 0
 if(x>Math.max(...p)+70||x<Math.min(...p)-70)return 1
 if(Math.max(...p.map(t=>Math.abs(t-x)))<=30)return -1
 return 0
}
function dist(p,q){return Math.hypot(...p.map((x,j)=>x-q[j]))*1000}
const frozen=new Map(json('frozen.json').map(([n,i,...v])=>[n+'/'+i,v]))
for(const n of ['orb','rtab']){
 const p=new Map(rows('poses/'+n+'.xyz').map(([i,...x])=>[i,x]))
 let paid=0,min=0,cnt={},total=0
 for(const [i,y] of p)if(p.has(i+10)){
   const x=dist(p.get(i+10),y),key=n+'/'+i
   const [claim,z,c,r]=frozen.get(key)
   assert(Math.abs(claim-x)<1e-6);frozen.delete(key);total++
   const E=vote(x,motion[i].slice(1)),C=vote(x,est[i]?.chain),I=vote(x,est[i]?.inertial)
   const reports=[E,C,I]
   const admissible=[-1,1].filter(t=>reports.filter(v=>v===-t).length<=1)
   const ans=admissible.length===2?'unknown':admissible[0]===1?'alarm':'inside'
   assert.equal(ans,z);assert.equal(c,E===C?22:43);assert.equal(r,E===C?'EC':'ECI')
   paid+=c;min+=E===C?22:C===I?41:43
   if(g.has(i)&&g.has(i+10)){
     const k=ans+(Math.abs(dist(g.get(i),g.get(i+10))-x)>50?'_bad':'_good')
     cnt[k]=(cnt[k]||0)+1
   }
 }
 assert.equal(total,ref[n].stats.total);assert.equal(paid,ref[n].stats.paid)
 assert.equal(min,ref[n].stats.oracle);assert.deepEqual(cnt,ref[n].counts.policy)
}
assert.equal(frozen.size,0)
console.log('Independent replay PASS')
