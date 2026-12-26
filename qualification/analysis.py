import numpy as np
from pathlib import Path
# Independent absolute orientation via Horn's symmetric quaternion matrix.
# Report both absolute RMSE and lag-10 distance error without alignment.
def score(data):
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

from collections import defaultdict
from itertools import product
groups=defaultdict(list)
for p in sorted(Path('.').rglob('*-base.txt.pairs')):
    series,seq,block,rep,order,_=p.name.split('-')
    q=p.with_name(p.name.replace('-base.', '-fix.'))
    a,b=np.loadtxt(p),np.loadtxt(q)
    common,i,j=np.intersect1d(a[:,0],b[:,0],return_indices=True)
    assert np.array_equal(a[i,4:7],b[j,4:7])
    groups[series+'-'+seq+('-confirm' if int(block)>=11 else '')].append((int(block),int(order),len(a),len(b),*score(a[i]),*score(b[j])))
assert len(groups)==8
for name,rows in sorted(groups.items()):
    r=np.array(rows)
    assert len(r)==(36 if name=='1-desk' else 16 if name.endswith('confirm') else 4)
    assert np.isfinite(r).all()
    print('PANEL',name,'pairs',len(r),'coverage min',r[:,2:5].min(0),'max',r[:,2:5].max(0))
    for m,label in [(5,'ATE'),(6,'LAG')]:
        a,b=r[:,m],r[:,m+3]
        d=b-a
        print(name,label,'medians',np.median(a),np.median(b),'mean delta',d.mean(),'paired range',min(d),max(d),'worse',sum(d>0))
        if name!='1-desk':
            print('runner mean deltas',[round(float(d[r[:,0]==k].mean()),4) for k in np.unique(r[:,0])])
            print('raw',np.column_stack([a,b]).round(4).tolist())
            continue
        block=np.array([d[r[:,0]==k].mean() for k in range(6)])
        half=2.570582*block.std(ddof=1)/np.sqrt(6)
        signs=np.array(list(product([-1,1],repeat=6)))
        print('runner deltas',block,'95pct CI',d.mean()-half,d.mean()+half,'two-sided runner flip p',np.mean(abs(signs@block)>=abs(block.sum())-1e-10))
        print('base first / fix first',*[d[r[:,1]==k].mean() for k in [0,1]])
        print('run sd',a.std(ddof=1),b.std(ddof=1))
        rng=np.random.default_rng(1024)
        draws=rng.integers(0,len(a),(100000,3))
        diff=np.median(b[draws],axis=1)-np.median(a[draws],axis=1)
        print('3-pair median difference interval',np.quantile(diff,[.025,.975]),'fraction >=0.417',np.mean(diff>=.417))
        # Resample entire runners for the original median contrast.
        idx=(rng.integers(0,6,(30000,6,1))*6+np.arange(6)).reshape(-1,36)
        print('median bootstrap',np.quantile(np.median(b[idx],1)-np.median(a[idx],1),[.025,.975]))
