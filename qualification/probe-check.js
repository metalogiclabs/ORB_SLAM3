const read=f=>JSON.parse(require('fs').readFileSync(f,'utf8'))
let out=read('sealed'), counts={}
for(let [k,rows] of Object.entries(read('panel'))){
 let best=null
 for(let [l,h,t,y] of rows){
  if(h/4+50>=l-50)continue
  if(!best||h<best.h||h===best.h&&t<best.t)best={l,h,t,y}
 }
 let [t,v]=out[k]
 if(t!==(best?.t??null))throw Error(k)
 if(best){
  let valid=[1,.25].map((s,i)=>Math.max(best.l*s-best.y,best.y-best.h*s)<=50?i:null).filter(x=>x!==null)
  if((valid[0]??null)!==v)throw Error(k)
 }
}
let truth=read('secret')
for(let [k,[t,v]] of Object.entries(out)){
 let c=counts[k.split('-')[0]]??={}
 let name=!t?'noProbe':v===null?'outside':(v===truth[k]?'correct':'wrong')+truth[k]
 c[name]=(c[name]||0)+1
 if(t)c[t]=(c[t]||0)+1
}
console.log('RESULT',JSON.stringify(counts))
