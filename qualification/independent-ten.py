"""Independent raw TUM trajectory replay, excluding the archived scores."""
from pathlib import Path
import json,math
def read(path):
    return [list(map(float,row.split())) for row in Path(path).read_text().splitlines() if row.strip() and not row.startswith('#')]
truth=read('gt')
t=read('original/frames')
pairs=sorted((abs(x[0]-y[0]),i,j) for i,x in enumerate(t) for j,y in enumerate(truth) if abs(x[0]-y[0])<.02)
g={}; used=set()
for _,i,k in pairs:
    if i not in g and k not in used:g[i]=truth[k][1:4];used.add(k)
def interp(a,t,laser):
    k=next(i for i,row in enumerate(a) if row[0]>=t)
    x,y=a[k-1:k+1]
    assert y[0]-x[0]<=.15 and (not laser or x[8]==y[8])
    return [u+(v-u)*(t-x[0])/(y[0]-x[0]) for u,v in zip(x[1:4],y[1:4])]
sources=[read('original/'+k+'.txt') for k in ['wheel','laser']]
for name,rows in json.loads(Path('labels/alarms.json').read_text()).items():
    for i,j,p,q,raw,d,w,l in rows:
        if p!='out' or q!='?' or i not in g or j not in g:continue
        ref=1000*math.dist(g[i],g[j])
        a,b=[1000*math.dist(interp(s,t[i][0],k),interp(s,t[j][0],k)) for k,s in enumerate(sources)]
        assert abs(w-a)<1e-5 and abs(l-b)<1e-5 and abs(a-b)<=50
        print('REPLAY',name,i,j,round(abs(ref-d),4),round(abs(ref-(a+b)/2),4))
