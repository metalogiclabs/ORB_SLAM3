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
let R={}
for(let [tracker,lag,i,j,d,ang,wd,wa,e,ld,la] of JSON.parse(fs.readFileSync('predictions.json'))){
 for(let m of [0,1]){
  let row=R[[tracker,lag,m].join('-')]??={}
  let inc=k=>row[k]=(row[k]||0)+1
  inc('total')
  const [c,w,tol,budget,label]=m?[ang,wa,5,2,la]:[d,wd,50,e,ld]
  if(w!==null&&!m)assert(Math.abs(e-20-1000*Math.sin(Math.min(180,wa+2)*Math.PI/360))<1e-8)
  const verdict=w===null?'?':(c+tol<w-budget||w+budget<c-tol)?'out':(c-tol<=w-budget&&w+budget<=c+tol)?'in':'?'
  assert.equal(verdict,label)
  if(!a.has(i)||!a.has(j)){inc('unscored');continue}
  let p=a.get(i),q=a.get(j),u=p.slice(4,8),v=q.slice(4,8)
  const dot=Math.abs(u.reduce((z,x,k)=>z+x*v[k],0))/(Math.hypot(...u)*Math.hypot(...v))
  const y=m?360/Math.PI*Math.acos(Math.min(1,dot)):1000*Math.hypot(...[1,2,3].map(k=>p[k]-q[k]))
  let bin=Math.abs(c-y)>tol?'bad':'good'
  inc(bin);inc(bin+'_'+label)
  if(w===null)inc('missing')
  else if(Math.abs(w-y)>budget)inc('violations')
 }
}
assert.deepEqual(R,JSON.parse(fs.readFileSync('counts.json')))
console.log('CHECK independent classification and association agree')
