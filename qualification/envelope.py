"""Outer bound for every planar mounting direction, with no fitted parameters."""
from pathlib import Path
import json, math
from collections import Counter
def read(name):return json.loads(Path(name+'.json').read_text())
data=read('offset')
for engine,rows in data.items():
    g={i:x for i,j,x,*_ in read(engine+'-score')}
    C=Counter()
    for i,j,d,cases in rows:
        if i not in g:continue
        gt=g[i]
        w,l,ew,el=cases['old'][:4]
        a,b,u,v=cases['full'][:4]
        # Recover horizontal radius from its known two-degree budget and
        # yaw from the original turn allowance. At saturation use a half turn.
        def maximum(old,new):
            diameter=(new-20)/math.sin(math.pi/180)
            sine=(old-20)/1000
            return diameter*(1 if sine>=1 else math.sin(math.asin(sine)-math.pi/180))
        dw=maximum(ew,u);dl=maximum(el,v)
        assert abs(a-w)<=dw+1e-5 and abs(b-l)<=dl+1e-5
        if abs((w+l)/2-gt)>50:
            C['midBad']+=1
            if abs((w+l)/2-gt)>(50+(dw+dl)/2+1e-5):C['midImpossible']+=1
        if abs(d-gt)<=50:continue
        C['bad']+=1
        for key,x,y in [('original',ew,el),('residual',u,v),('zero',0,0)]:
            # No sign or direction choice within radius can make BOTH reject.
            if abs(w-d)+dw+1e-5<=50+x or abs(l-d)+dl+1e-5<=50+y:
                C[key+'Impossible']+=1
        if cases['full'][-1]=='in':
            C['falseInside']+=1
            if abs(w-gt)>u+dw+1e-5 and abs(l-gt)>v+dl+1e-5:C['bothImpossible']+=1
    print('ENVELOPE',engine,dict(C))
