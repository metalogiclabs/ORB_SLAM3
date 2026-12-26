// Independent reference association, decisions and confusion counts.
const fs=require('fs'), assert=require('assert/strict')
const lines=f=>fs.readFileSync(f,'utf8').trim().split(/\r?\n/).filter(x=>x.trim()&&!x.startsWith('#')).map(x=>x.trim().split(/\s+/).map(Number))
const a=lines('frames'),b=lines('truth.txt'),pairs=[]
for(let i=0;i<a.length;i++)for(let j=0;j<b.length;j++){
  const dt=Math.abs(a[i][0]-b[j][0])
  if(dt<.02)pairs.push([dt,i,j])
}
pairs.sort((x,y)=>x[0]-y[0]||x[1]-y[1]||x[2]-y[2])
const g=new Map(),used=new Set()
for(const [dt,i,j] of pairs)if(!g.has(i)&&!used.has(j)){g.set(i,b[j].slice(1,4));used.add(j)}
const dist=(x,y)=>Math.hypot(...x.map((v,i)=>v-y[i]))*1000
const motion=lines('motion.txt'),expected=new Map()
for(const f of fs.readdirSync('poses')){
 const poses=new Map(lines('poses/'+f).map(([i,x,y,z])=>[i,[x,y,z]]))
 for(const [i,x] of poses)if(poses.has(i+10))expected.set(f+'/'+i,dist(x,poses.get(i+10)))
}
const counts={}
for(const [f,i,x,u,v,d] of JSON.parse(fs.readFileSync('decisions.json'))){
 assert(Math.abs(expected.get(f+'/'+i)-x)<1e-7);expected.delete(f+'/'+i)
 assert.deepEqual(motion[i],[i,u,v])
 let tag='unknown'
 if(u>=0&&v>=0&&Math.abs(u-v)<=20){
   if((x-u>70&&x-v>70)||(u-x>70&&v-x>70))tag='alarm'
   else if(Math.max(Math.abs(x-u),Math.abs(x-v))<=30)tag='inside'
 }
 assert.equal(tag,d)
 const name=f=='rtab.xyz'?'rtab':f.includes('-base.')?'base':'fix'
 const c=counts[name]??={}
 const add=k=>c[k]=(c[k]||0)+1
 add('claims')
 if(!g.has(i)||!g.has(i+10)){add('missing');continue}
 const gt=dist(g.get(i),g.get(i+10))
 add('scored');add(d+(Math.abs(x-gt)>50?'_bad':'_good'))
}
assert.equal(expected.size,0)
const summary=JSON.parse(fs.readFileSync('score.json'))
for(const [n,c] of Object.entries(counts))for(const [k,v] of Object.entries(c))assert.equal(summary[n][k],v)
console.log('Independent replay PASS',JSON.stringify(counts))
