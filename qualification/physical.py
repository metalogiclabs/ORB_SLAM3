import math
from bridge import *
from predict import claim
from repair import repair
def samples(times,path):
    x=np.loadtxt(path)
    out={}
    for i,t in enumerate(times):
        k=x[:,0].searchsorted(t)
        if not 0<k<len(x): continue
        a,b=x[k-1:k+1].copy()
        if b[0]-a[0]>.15 or (path=='laser.txt' and a[8]!=b[8]):continue
        if a[4:8]@b[4:8]<0:b[4:8]*=-1
        z=a+(b-a)*((t-a[0])/(b[0]-a[0]))
        if np.linalg.norm(z[4:8])>.9:out[i]=z
    return out
def source(x,i,j,laser=False):
    if i not in x or j not in x or (laser and x[i][8]!=x[j][8]):return None,None
    d,a=claim(x[i],x[j])
    return d,20+1000*math.sin(math.radians(min(180,a+2))/2)
def measure(t,p,steps):
    wheels=samples(t,'wheel.txt'); scans=samples(t,'laser.txt')
    out=[]
    for i in sorted(p):
        j=i+10
        if j not in p:continue
        raw=mag(rel(p[i],p[j]))[0]
        d=None
        if all(k in steps for k in range(i+1,j+1)):
            v=np.eye(4)
            for k in range(i+1,j+1):v=v@steps[k]
            d=mag(v)[0]
        w,ew=source(wheels,i,j)
        l,el=source(scans,i,j,True)
        out.append([i,j,raw,d,w,l,ew,el,*repair(raw,d,w,l,ew,el)])
    return out
def native(t,name):
    poses={};relative={};o={}
    if name=='orb':
        a=np.loadtxt('orb.txt'); s=np.loadtxt('steps.txt')
        assert np.allclose(t,a[:,0],rtol=0,atol=.000002) and np.all(a[:,0]==s[:,0])
        poses={i:mat(x[2:]) for i,x in enumerate(a) if x[1]==2}
        relative={i:mat(x[2:]) for i,x in enumerate(s) if x[1]}
    else:
        lines=Path('rtab-live.txt').read_text().splitlines()
        assert len(lines)==len(t)
        for i,line in enumerate(lines):
            a=np.array(line.split(),float)
            assert abs(t[i]-a[0])<.000002
            if a[1]:
                poses[i],o[i]=[np.vstack((b,[0,0,0,1])) for b in a[2:].reshape(2,3,4)]
                if i-1 in o:relative[i]=rel(o[i-1],o[i])
    assert len(poses)>10
    steps={};switch=[]
    for i,v in relative.items():
        if i-1 not in poses or i not in poses:continue
        raw=rel(poses[i-1],poses[i])
        mm,deg=mag(raw@np.linalg.inv(v))
        if mm>500 or deg>30:steps[i]=v;switch.append(i)
        else:steps[i]=raw
    print('COVER',name,len(t),len(poses),len(steps),switch)
    return measure(t,poses,steps)
if __name__=='__main__':
    t=np.loadtxt('frames')[:,0]
    assert np.all(np.diff(t)>0)
    data={name:native(t,name) for name in ['orb','rtab']}
    Path('decisions.json').write_text(json.dumps(data,allow_nan=False,default=lambda v:v.item()))
