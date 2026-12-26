"""Prediction stage. No reference file or reference-based frame selection."""
from pathlib import Path
import numpy as np
import math,json

def angle(a,b):
    q=a[4:8]; r=b[4:8]
    return math.degrees(2*math.acos(min(1.,abs(float(q@r))/np.linalg.norm(q)/np.linalg.norm(r))))

def claim(a,b):
    return [1000*float(np.linalg.norm(a[1:4]-b[1:4])),angle(a,b)]

def decision(c,w,e,t):
    if w is None: return '?'
    if abs(c-w)>e+t: return 'out'
    if abs(c-w)+e<=t: return 'in'
    return '?'

def associate(times,poses):
    match={}
    for a in poses:
        i=int(np.argmin(abs(times-a[0])))
        if abs(times[i]-a[0])<=.002:
            assert i not in match
            match[i]=a
    return match

def main():
    times=np.loadtxt('frames')[:,0]
    assert np.all(np.diff(times)>0)
    raw=np.loadtxt('laser.txt')
    assert np.isfinite(raw).all() and np.all(np.diff(raw[:,0])>=0)
    # Wheel poses are interpolated only within 150 ms brackets.
    def sample(t):
        k=int(raw[:,0].searchsorted(t))
        if not 0<k<len(raw): return
        a,b=raw[k-1:k+1,:8].copy()
        if b[0]-a[0]>.15 or raw[k,8]!=raw[k-1,8]: return
        if a[4:]@b[4:]<0: b[4:]*=-1
        p=a+(b-a)*((t-a[0])/(b[0]-a[0]))
        assert np.linalg.norm(p[4:])>.9
        return np.append(p,raw[k,8])
    wheel=[sample(t) for t in times]
    print('frames',len(times),'laser count',len(raw),'bracketed',sum(a is not None for a in wheel))
    assert any(a is not None for a in wheel)
    rows=[]
    for engine in ['orb','rtab']:
        path=Path(engine+'.txt')
        if not path.exists(): continue
        poses=np.loadtxt(path,ndmin=2)
        if engine=='orb':
            poses=np.delete(poses[poses[:,1]==2],1,axis=1)
        assert poses.shape[1]>=8 and np.isfinite(poses).all()
        x=associate(times,poses)
        print(engine,len(poses),len(x))
        assert len(x)>.8*len(poses)
        for lag in (10,30):
            for i,a in x.items():
                j=i+lag
                if j not in x: continue
                dist,turn=claim(a,x[j])
                wd=wa=err=None
                if wheel[i] is not None and wheel[j] is not None and wheel[i][8]==wheel[j][8]:
                    wd,wa=claim(wheel[i],wheel[j])
                    # 0.50 m maximum radius, base displacement budget 20 mm,
                    # relative rotation budget 2 deg. Includes interpolation.
                    err=20+1000*math.sin(math.radians(min(180,wa+2))/2)
                rows.append([engine,lag,i,j,dist,turn,wd,wa,err,decision(dist,wd,err,50),decision(turn,wa,2,5)])
    assert rows
    Path('laser.json').write_text(json.dumps(rows,allow_nan=False))
if __name__=='__main__': main()
