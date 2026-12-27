"""Compare consecutive public poses to the same step inside the tracker.
Inputs contain no reference poses. Derive both series before reference matching.
"""
from pathlib import Path
import json
import numpy as np
from scipy.spatial.transform import Rotation

def mat(v):
    T=np.eye(4)
    T[:3,:3]=Rotation.from_quat(v[3:7]).as_matrix()
    T[:3,3]=v[:3]
    return T
def rel(a,b):
    return np.linalg.solve(a,b)
def mag(T):
    return [float(np.linalg.norm(T[:3,3])*1000),float(np.degrees(Rotation.from_matrix(T[:3,:3]).magnitude()))]
def trace(path):
    events=[]; rows={}
    for line in path.open():
        if line.startswith('EVENT '):
            events.append(line.strip())
        if line.startswith('TRACE '):
            r=np.array(list(map(float,line.split()[1:])))
            assert r.shape==(14,)
            rows[round(r[0],6)]=(r,events)
            events=[]
    return rows

def replay(root,flag):
    p=np.loadtxt(root/f'pose-{flag}.txt')
    ts=np.loadtxt(root/'frames')[:,0]
    assert len(ts)==len(p) and np.max(abs(ts-p[:,0]))<2e-6
    saved=trace(root/f'trace-{flag}.log')
    rows=[saved.get(round(t,6)) for t in ts]
    poses=[mat(v[2:]) if v[1]==2 else None for v in p]
    steps={}; alarms=[]; stats=[]
    for i in range(1,len(ts)):
        if rows[i] is None or poses[i] is None or poses[i-1] is None: continue
        r,events=rows[i]
        old=poses[i-1]; aligned=mat(r[7:]); new=poses[i]
        raw=rel(old,new); delta=rel(aligned,new)
        shift=rel(old,aligned)
        assert np.allclose(raw,shift@delta)
        steps[i]=delta
        info=[int(z) for z in r[1:7]]
        prev=[int(z) for z in rows[i-1][0][1:7]] if rows[i-1] else None
        stats.append([i,mag(raw),mag(shift),mag(delta),prev,info,events])
        if i==572 or mag(raw)[0]>500 or mag(raw)[1]>30 or mag(shift)[0]>500 or events:
            print('TRACEPOINT',root,flag,i,np.array([mag(raw),mag(shift),mag(delta)]).round(2).tolist(),prev,info,events)
    predictions=[]
    for lag in (1,10):
        for i in range(len(ts)-lag):
            j=i+lag
            if poses[i] is None or poses[j] is None: continue
            same=all(k in steps for k in range(i+1,j+1))
            acc=np.eye(4)
            if same:
                for k in range(i+1,j+1): acc=acc@steps[k]
            predictions.append([i,j,mag(rel(poses[i],poses[j])),mag(acc) if same else None])
    return {'events':stats,'predictions':predictions}

if __name__=='__main__':
    out={}
    for root in sorted(Path('data').glob('audit-*')):
        for flag in [1,0]:
            out[root.name+'-'+str(flag)]=replay(root,flag)
    assert out
    Path('pred.json').write_text(json.dumps(out,allow_nan=False))
