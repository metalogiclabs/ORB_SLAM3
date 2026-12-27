"""Separate reference format, nearest timestamp and quaternion implementation."""
from pathlib import Path
from collections import Counter
import bisect,math,json
def read(f):
    return [list(map(float,l.split())) for l in Path(f).read_text().splitlines() if l.strip() and not l.startswith('#')]
arm=json.loads(Path('extrinsics.json').read_text())['d400_color'][:3]
def position(row):
    _,x,y,z,a,b,c,d=row
    r,s,t=arm
    a,b,c,d=[e/math.hypot(a,b,c,d) for e in (a,b,c,d)]
    return [1000*(x+(1-2*b*b-2*c*c)*r+2*(a*b-c*d)*s+2*(a*c+b*d)*t),
            1000*(y+2*(a*b+c*d)*r+(1-2*a*a-2*c*c)*s+2*(b*c-a*d)*t),
            1000*(z+2*(a*c-b*d)*r+2*(b*c+a*d)*s+(1-2*a*a-2*b*b)*t)]
data=sorted(read('truth'))
times=[r[0] for r in data]
g={}
for i,(t,_) in enumerate(read('frames')):
    k=bisect.bisect_left(times,t)
    v=min(data[max(0,k-1):k+1],key=lambda a:abs(a[0]-t))
    if abs(t-v[0])<.020:g[i]=position(v)
assert g
for e,rows in json.loads(Path('offset.json').read_text()).items():
    c=Counter()
    for i,j,d,arms in rows:
        if i not in g or j not in g:continue
        truth=math.dist(g[i],g[j])
        bad=abs(truth-d)>50
        c['matched']+=1;c['bad']+=bad
        for k,(w,l,a,b,*_) in arms.items():
            reject=min(abs(w-d)-a,abs(l-d)-b)>50
            accept=max(abs(w-d)+a,abs(l-d)+b)<=50
            c[k+'Hit']+=reject and bad
            c[k+'FP']+=reject and not bad
            c[k+'FI']+=accept and bad
            c[k+'Mbad']+=abs(w+l-2*truth)>100
    print('PACKAGE',e,json.dumps(c))
