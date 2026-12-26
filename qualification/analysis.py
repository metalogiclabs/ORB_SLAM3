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
    groups[series+'-'+seq].append((int(block),int(order),len(a),len(b),*score(a[i]),*score(b[j])))
counts={'1-desk':44,'1-desk2':24,'1-room':24,'1-rpy':12,'1-xyz':8,'2-xyz':4,'3-structure_texture_near':8}
assert set(groups)==set(counts)
passed=True
for name,rows in sorted(groups.items()):
    r=np.array(rows)
    assert len(r)==counts[name] and np.all(r[:,2]==r[:,3]) and np.all(r[:,3]==r[:,4])
    assert np.isfinite(r).all()
    print('PANEL',name,len(r),'coverage',r[:,2:5].min(0),r[:,2:5].max(0))
    for m,label in [(5,'ATE'),(6,'LAG')]:
        a,b=r[:,m],r[:,m+3]
        d=b-a
        print(name,label,'medians',np.median(a),np.median(b),'mean delta',d.mean(),'paired range',min(d),max(d),'worse',sum(d>0),'within1mm',np.median(b)-np.median(a)<=1)
        passed &= np.median(b)-np.median(a)<=1
        if max(r[:,0])>=50:
            for part in [r[:,0]<50,r[:,0]>=50]:
                print('subset',name,label,len(a[part]),np.median(a[part]),np.median(b[part]))
        print('raw',np.column_stack([a,b]).round(4).tolist())

assert passed, 'median increase exceeded 1 mm'
