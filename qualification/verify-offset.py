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

def rotate(q,v):
    x,y,z,s=q
    def cross(a,b):
        return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
    u=cross(q,v); h=cross(q,u)
    return [a+2*(s*b+c) for a,b,c in zip(v,u,h)]

cal=json.loads(Path('extrinsics.json').read_text())
r=cal['d400_color'][:3]; l=cal['laser']
s=rotate([-l[3],-l[4],-l[5],l[6]],[x-y for x,y in zip(r,l)])
def corrected(tab,i,j,arm,sign):
    p,a,_=tab[i]; q,b,_=tab[j]
    delta=[y-x+sign*(v-u) for x,y,u,v in zip(p,q,rotate(a,arm),rotate(b,arm))]
    return 1000*math.hypot(*delta)
for engine,rows in json.loads(Path('offset.json').read_text()).items():
    src=json.loads(Path('decisions.json').read_text())[engine]
    assert [(r[0],r[1]) for r in rows]==[(i,j) for i,j,d,c,w,l,*_ in src if w!=None and l!=None]
    for i,j,d,answers in rows:
        for key,(w,l,ew,el,alarm,proposal,cert,radius,status) in answers.items():
            sign={'reversed':-1,'geometry':1,'full':1}.get(key,0)
            for x,e,tab,arm in [(w,ew,W,r),(l,el,L,s)]:
                check(x,corrected(tab,i,j,arm,sign))
                a,lo,hi=interval(tab,i,j)
                check(e,hi-a if key in ('old','geometry') else 20+2000*math.hypot(*arm[:2])*math.sin(math.radians(1)))
            ends=[w-ew,w+ew,l-el,l+el]
            reject=all(hi<d-50 or lo>d+50 for lo,hi in [ends[:2],ends[2:]])
            assert reject==alarm and status==('out' if reject else 'in' if min(ends)>=d-50 and max(ends)<=d+50 else '?')
            check(proposal,(w+l)/2 if reject and abs(w-l)<=50 else None)
            low=max(0,min(ends));high=max(ends)
            center=(low+high)/2
            check(cert,center if reject and high-low<=100 and all(abs(y-center)<=50 for y in ends) else None)
    print('CHECK',engine,len(rows),len(rows)*5)
