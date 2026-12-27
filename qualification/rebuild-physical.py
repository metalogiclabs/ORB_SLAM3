"""Independent decision replay. Standard library only. No labels or prediction code."""
import json,bisect,math
from pathlib import Path
def read(file):
    return [list(map(float,l.split())) for l in Path(file).read_text().splitlines()]
frames=read('frames')
def interpolate(file,laser):
    data=read(file); clock=[x[0] for x in data]; out={}
    for i,(t,_) in enumerate(frames):
        k=bisect.bisect_left(clock,t)
        if k==0 or k==len(clock):continue
        a,b=data[k-1:k+1]
        if b[0]-a[0]>.15 or laser and a[8]!=b[8]:continue
        f=(t-a[0])/(b[0]-a[0])
        sign=1 if sum(x*y for x,y in zip(a[4:8],b[4:8]))>=0 else -1
        xyz=[(1-f)*x+f*y for x,y in zip(a[1:4],b[1:4])]
        q=[(1-f)*x+sign*f*y for x,y in zip(a[4:8],b[4:8])]
        n=math.hypot(*q)
        if n>.9:out[i]=(xyz,[x/n for x in q],a[8] if laser else 0)
    return out
def interval(tab,i,j):
    if i not in tab or j not in tab or tab[i][2]!=tab[j][2]:return
    (p,a,_),(q,b,_)=tab[i],tab[j]
    d=1000*math.dist(p,q)
    theta=math.acos(min(1,abs(sum(x*y for x,y in zip(a,b)))))
    e=20+1000*math.sin(min(math.pi/2,theta+math.pi/180))
    return d,d-e,d+e
W=interpolate('wheel.txt',False);L=interpolate('laser.txt',True)
def check(x,y):
    assert x==y or x is not None and y is not None and abs(x-y)<1e-3,(x,y)
for engine,rows in json.loads(Path('decisions.json').read_text()).items():
    if engine=='orb':pos={i:a[2:5] for i,a in enumerate(read('orb.txt')) if a[1]==2}
    else:pos={i:a[5:14:4] for i,a in enumerate(read('rtab-live.txt')) if a[1]}
    assert [(r[0],r[1]) for r in rows]==[(i,i+10) for i in pos if i+10 in pos]
    for i,j,raw,d,w,l,ew,el,alarm,mid,cert,radius,status in rows:
        check(raw,math.dist(pos[i],pos[j])*1000)
        a,b=interval(W,i,j),interval(L,i,j)
        if a is None or b is None:
            assert not alarm and status=='missing' and mid is None and cert is None
            continue
        check(a[0],w); check(b[0],l)
        check(a[2]-w,ew);check(b[2]-l,el)
        def verdict(x):
            if x is None:return 'missing'
            if all(hi<x-50 or lo>x+50 for _,lo,hi in (a,b)):return 'out'
            if all(x-50<=lo<=hi<=x+50 for _,lo,hi in (a,b)):return 'in'
            return '?'
        assert alarm==(verdict(raw)=='out') and status==verdict(d)
        check(mid,(a[0]+b[0])/2 if alarm and abs(a[0]-b[0])<=50 else None)
        lo=max(0,min(a[1],b[1]));hi=max(a[2],b[2])
        check(radius,(hi-lo)/2 if alarm else None)
        check(cert,(hi+lo)/2 if alarm and hi-lo<=100 and verdict((hi+lo)/2)=='in' else None)
    print('REBUILT',engine,len(rows))
