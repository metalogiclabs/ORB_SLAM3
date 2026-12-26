import numpy as np
from pathlib import Path
# Independent absolute orientation via Horn's symmetric quaternion matrix.
# Report both absolute RMSE and lag-10 distance error without alignment.
def score(p):
    data=np.loadtxt(p)
    t=data[:,0].astype(int)
    assert np.isfinite(data).all() and np.all(np.diff(t)>0)
    a,b=data[:,1:4],data[:,4:7]
    x,y=a-a.mean(axis=0),b-b.mean(axis=0)
    M=x.T@y
    z=np.array([M[1,2]-M[2,1],M[2,0]-M[0,2],M[0,1]-M[1,0]])
    K=np.zeros((4,4))
    K[0,0]=M.trace()
    K[0,1:]=K[1:,0]=z
    K[1:,1:]=M+M.T-np.eye(3)*M.trace()
    e=np.linalg.eigvalsh(K)[-1]
    rmse=np.sqrt(((x*x+y*y).sum()-2*e)/len(t))
    mask=t[10:]-t[:-10]==10
    dist=lambda s:np.linalg.norm(s[10:]-s[:-10],axis=1)[mask]
    rel=np.sqrt(np.mean((dist(a)-dist(b))**2))
    return len(t),1000*rmse,1000*rel
for seq in ('desk','xyz'):
    scores={}
    for version in ('baseline','normalized','repaired'):
        files=sorted(Path('.').rglob(seq+'-'+version+'-*.pairs'))
        assert len(files)==3,files
        vals=np.array([score(p) for p in files])
        scores[version]=np.median(vals,0)
        print(seq,version,vals.round(4).tolist(),'median',scores[version])
    b=scores['baseline']; r=scores['repaired']
    # 1 mm absolute non-inferiority margin on median errors, no coverage loss.
    print('GATE',seq,r[0]>=b[0] and np.all(r[1:]<=b[1:]+1))
    assert r[0]>=b[0] and np.all(r[1:]<=b[1:]+1)
