// Independent partition refinement. Check swept edges via union of
// forbidden cells. Static 10 mm radius disc in 40 mm square cells.
const fs=require('fs')
for(let i=0;i<6;i++){
 const [raw,path]=JSON.parse(fs.readFileSync('model'+i+'.json'))
 const maps=raw.map(a=>new Map(a.map(([x,y,b])=>[[x,y].join(),b])))
 const start=[0,0,'0000']
 function step([x,y,s],a,b){
   if(Math.abs(x-a)+Math.abs(y-b)!==1)throw Error('not adjacent')
   const keys=maps.map(m=>m.get([a,b].join()))
   if(keys.includes(undefined))return null
   const labels=keys.map((v,k)=>s[k]+v)
   return [a,b,labels.map(t=>labels.indexOf(t)).join('')]
 }
 const done=z=>new Set(z[2]).size===4
 if(path){
    let p=start
    if(path[0].join()!=='0,0')throw Error()
    for(const [a,b] of path.slice(1))p=step(p,a,b)
    if(!done(p))throw Error('unresolved')
 }
 let q=[start], dist=new Map([[start.join(),0]])
 for(let p of q){
   for(let [a,b] of [[0,-1],[0,1],[-1,0],[1,0]]){
     let t=step(p,p[0]+a,p[1]+b)
     if(t&&!dist.has(t.join())){
       q.push(t);dist.set(t.join(),dist.get(p.join())+1)
     }
   }
 }
 let best=Infinity
 for(let p of q){
   let d=dist.get(p.join())
   if(done(p))best=Math.min(best,d)
   for(let [a,b] of [[0,-1],[0,1],[-1,0],[1,0]]){
     let t=step(p,p[0]+a,p[1]+b)
     if(t&&!(dist.get(t.join())<=d+1))throw Error('certificate')
   }
 }
 if(best!==(path?path.length-1:Infinity))throw Error('nonminimal')
 console.log('RESULT',i,'states',q.length,'mm',best*40)
}