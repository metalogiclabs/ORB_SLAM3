"""Post-score audit. Reconstruct both alarms from source poses, without using scored decisions to tune."""
import numpy as np, json
from scipy.spatial.transform import Rotation, Slerp
from pathlib import Path
from collections import Counter
f=np.loadtxt('frames')[:,0]
ref=np.loadtxt('truth.txt')
print("CLOCK",len(ref),"reversals",int(sum(np.diff(ref[:,0])<0)))
ref=ref[np.argsort(ref[:,0],kind="stable")]
_,ids,n=np.unique(ref[:,0],return_index=True,return_counts=True)
print("DUPLICATE stamp groups omitted",int(sum(n>1)))
ref=ref[ids[n==1]]
assert (np.diff(ref[:,0])>0).all()
def read(name):
    p=np.loadtxt(name+'.txt')
    if name=='orb':p=p[p[:,1]==2][:,[0,2,3,4,5,6,7,8]]
    return {int(np.argmin(abs(f-v[0]))):v[:8] for v in p}
def interp(raw,t,limit):
    i=np.searchsorted(raw[:,0],t)
    if i==0 or i==len(raw) or raw[i,0]-raw[i-1,0]>limit:return
    a,b=raw[i-1:i+1,:8].copy()
    if a[4:]@b[4:]<0:b[4:]*=-1
    return a+(b-a)*(t-a[0])/(b[0]-a[0])
def diff(a,b):
    return 1000*np.linalg.norm(b[1:4]-a[1:4]),np.linalg.norm((Rotation.from_quat(a[4:8]).inv()*Rotation.from_quat(b[4:8])).as_rotvec(degrees=True))
A={k:read(k) for k in ['orb','rtab']}
W=[np.loadtxt(k+'.txt') for k in ['wheel','laser']]
P=json.loads(Path('both.json').read_text())
out=Counter()
for name,lag,i,j,d,a,w,l,td,ta in P:
    if lag!=10 or 'out' not in [td,ta]:continue
    c=diff(A[name][i],A[name][j])
    assert np.allclose(c,(d,a),atol=.00001)
    reports=[diff(interp(p,f[i],.15),interp(p,f[j],.15)) for p in W]
    for (r,s),stored in zip(reports,[w,l]):
        assert np.allclose([r,s],stored[:2],atol=.00001)
    for m,flag in enumerate((td,ta)):
        if flag!='out':continue
        threshold=[50,5][m]
        margins=[abs(c[m]-u[m])-threshold-(2 if m else 20+1000*np.sin(np.deg2rad(min(180,u[1]+2))/2)) for u in reports]
        assert min(margins)>0
        values=[]
        for shift in (-.01,0,.01):
            p,q=[interp(ref,f[k]+shift,.04) for k in (i,j)]
            if p is not None and q is not None:values.append(diff(p,q)[m])
        strong=len(values)==3 and min(abs(c[m]-v) for v in values)>threshold
        out[name,m,strong]+=1
        print('AUDIT',name,m,i,j,round(c[m],3),[round(float(u[m]),3) for u in reports],round(float(min(margins)),3),[round(float(v),3) for v in values],strong)
print('CHECK',out)
