from pathlib import Path
from collections import Counter
import numpy as np
import json,math,sys

t=np.loadtxt('frames')[:,0]
g=np.loadtxt('truth.txt')
offers=[]
for i,x in enumerate(t):
    for k in np.flatnonzero(abs(g[:,0]-x)<.02):
        offers.append((abs(g[k,0]-x),i,int(k)))
match={}
used=set()
for dt,i,k in sorted(offers):
    if i not in match and k not in used:
        match[i]=g[k]
        used.add(k)
def actual(a,b):
    qa=a[4:8]/np.linalg.norm(a[4:8])
    qb=b[4:8]/np.linalg.norm(b[4:8])
    if qa@qb<0: qb=-qb
    return (1000*np.linalg.norm(a[1:4]-b[1:4]),
            math.degrees(4*math.atan2(np.linalg.norm(qa-qb),np.linalg.norm(qa+qb))))

for source in ['predictions','laser','both']:
    P=json.loads(Path(source+'.json').read_text())
    result={}
    examples={}
    for row in P:
        engine,lag,i,j,d,a=row[:6]
        reports=[row[6:9]] if source!='both' else row[6:8]
        for m,(c,tol,label) in enumerate([(d,50,row[-2]),(a,5,row[-1])]):
            key=f'{engine}-{lag}-{m}'
            r=result.setdefault(key,Counter())
            r['total']+=1
            if i not in match or j not in match:
                r['unscored']+=1
                continue
            y=actual(match[i],match[j])[m]
            bad=abs(c-y)>tol
            r['bad' if bad else 'good']+=1
            r[('bad' if bad else 'good')+'_'+label]+=1
            witnesses=[(p[m],p[2] if m==0 else 2) for p in reports]
            if any(w is None for w,b in witnesses): r['missing']+=1
            elif all(abs(w-y)>b for w,b in witnesses): r['violations']+=1
            if label=='out':
                k=key+('-hit' if bad else '-false')
                if k not in examples or abs(c-y)>examples[k][-1]:
                    examples[k]=[i,j,c,y,*[w for w,b in witnesses],abs(c-y)]
    for key in sorted(result): print('SCORE',source,key,dict(result[key]))
    for k,v in sorted(examples.items()): print('EXAMPLE',source,k,[round(float(a),4) for a in v])
    Path(source+'-counts.json').write_text(json.dumps(result,sort_keys=True))
