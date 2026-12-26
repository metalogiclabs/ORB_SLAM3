const fs=require('fs'),assert=require('assert/strict')
const table=p=>fs.readFileSync(p,'utf8').trim().split(/\r?\n/).filter(x=>x.trim()&&!x.trim().startsWith('#')).map(x=>x.trim().split(/\s+/).map(Number))
const f=table('frames'),g=table('truth.txt'), edges=[]
for(let i=0;i<f.length;i++)for(let j=0;j<g.length;j++){
  const dt=Math.abs(f[i][0]-g[j][0])
  if(dt<.02)edges.push([dt,i,j])
}
const a=new Map, used=new Set
for(const [,i,j] of edges.sort((x,y)=>x[0]-y[0]||x[1]-y[1]||x[2]-y[2])){
  if(!a.has(i)&&!used.has(j)){a.set(i,g[j]);used.add(j)}
}
for(const src of ['predictions','laser','both']){
let R={}
for(const raw of JSON.parse(fs.readFileSync(src+'.json'))){
 const [tracker,lag,i,j,d,ang]=raw
 const reports=src==='both'?raw.slice(6,8):[raw.slice(6,9)]
 for(let m of [0,1]){
  let row=R[[tracker,lag,m].join('-')]??={}
  let inc=k=>row[k]=(row[k]||0)+1
  inc('total')
  let c=m?ang:d,tol=m?5:50,label=raw.at(m-2)
  const intervals=reports.map(([wd,wa,e])=>{
    if(wd===null)return null
    const b=m?2:20+1000*Math.sin(Math.min(180,wa+2)*Math.PI/360)
    if(!m)assert(Math.abs(e-b)<1e-8)
    const w=m?wa:wd
    return [w-b,w+b]
  })
  const verdict=intervals.every(k=>k&&(c+tol<k[0]||k[1]<c-tol))?'out':
       intervals.every(k=>k&&c-tol<=k[0]&&k[1]<=c+tol)?'in':'?'
  assert.equal(verdict,label)
  if(!a.has(i)||!a.has(j)){inc('unscored');continue}
  let p=a.get(i),q=a.get(j),u=p.slice(4,8),v=q.slice(4,8)
  const dot=Math.abs(u.reduce((z,x,k)=>z+x*v[k],0))/(Math.hypot(...u)*Math.hypot(...v))
  const y=m?360/Math.PI*Math.acos(Math.min(1,dot)):1000*Math.hypot(...[1,2,3].map(k=>p[k]-q[k]))
  let bin=Math.abs(c-y)>tol?'bad':'good'
  inc(bin);inc(bin+'_'+label)
  if(intervals.includes(null))inc('missing')
  else if(intervals.every(k=>y<k[0]||y>k[1]))inc('violations')
 }
}
assert.deepEqual(R,JSON.parse(fs.readFileSync(src+'-counts.json')))
console.log('CHECK independent classification and association agree')

}
