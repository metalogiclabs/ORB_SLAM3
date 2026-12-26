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

def read(folder, expected):
    groups = defaultdict(list)
    for p in sorted(Path(folder).rglob('*-base.txt.pairs')):
        series,seq,block,rep,order,_=p.name.split('-')
        a,b=[np.loadtxt(q) for q in (p,p.with_name(p.name.replace('-base.', '-fix.')))]
        if not np.array_equal(a[:,0],b[:,0]):
            print('COVERAGE CHANGE',p,len(a),len(b))
            common,ai,bi=np.intersect1d(a[:,0],b[:,0],return_indices=True)
            a,b=a[ai],b[bi]
        assert np.array_equal(a[:,4:7],b[:,4:7])
        groups[series+'-'+seq,int(block)].append([score(a)[1:],score(b)[1:]])
    print(folder,'blocks',len(groups),'pairs',sum(map(len,groups.values())))
    assert len(groups)==expected
    target=dict(discovery=32,validation=60,precision=64,historical=32)[folder]
    if folder=='precision':
        # Run 51968811669 job 160678720437 aborted in baseline repetition 2.
        assert set(b for seq,b in groups)==set(range(50,63))
        if len(groups['1-room',62])==2:
            print('INCOMPLETE room 62 baseline SIGABRT, two pairs missing; descriptive only')
            target-=2
        else:
            print('room 62 replaced by retry, original SIGABRT remains unresolved')
    assert sum(map(len,groups.values()))==target
    return {k:np.array(v) for k,v in groups.items()}

g=read('discovery',8)
X=np.array([g['1-rpy',k] for k in range(8)])
assert X.shape==(8,4,2,2)
def select(X):
    base=np.median(X[:,:,0,:],axis=(0,1))
    m=np.median(X[:,:,1,:],axis=1)
    ok=np.flatnonzero((m<=base+1).all(axis=1))
    return base,m,sorted(map(int,ok),key=lambda k:(k.bit_count(),k))
base,m,ok=select(X)
print('common baseline',base,'passing',ok,'medians',m)
for j in range(4):
    print('omit repetition',j,select(np.delete(X,j,axis=1))[2])
# Exhaustive certificate for the measured panel rounded to micrometres.
panels=[select(X)]+[select(np.delete(X,j,axis=1)) for j in range(4)]
worst=np.max([results-baseline for baseline,results,_ in panels],axis=(0,2))
assert set(np.flatnonzero(worst<=1))=={2,3,6,7}
print('worst excess over baseline mm',worst)
vals=np.rint(m*1000).astype(int).tolist()
a,b=np.rint(base*1000).astype(int)
assert ok and ok[0]==2
with open('Selection.lean','w') as f:
    print('import Std\ndef panel : List (Nat × Nat) := ['+', '.join(str(tuple(r)) for r in vals)+']',file=f)
    print(f"""def passes (k : Fin 8) : Bool :=
  let (x,y) := panel[k.val]!
  decide (x ≤ {a+1000} ∧ y ≤ {b+1000})
theorem tie : passes 2 = true ∧ passes 4 = true ∧ passes 0 = false := by decide
def worst : List Int := {np.rint(worst*1000).astype(int).tolist()}
def stable (k : Fin 8) : Bool := decide (worst[k.val]! ≤ 1000)
theorem minimum : stable 2 = true ∧
    ∀ k : Fin 8, stable k = true → k.val % 4 ≥ 2 := by decide
#print axioms minimum""",file=f)
for name,count in [('validation',16),('historical',8),('precision',13)]:
    groups=read(name,count)
    for s in sorted(set(k[0] for k in groups)):
        data=[v for (seq,k),v in groups.items() if seq==s]
        v=np.concatenate(data)
        med=np.median(v,axis=0)
        delta=v[:,1]-v[:,0]
        print(name,s,len(v),'medians',med.flatten().round(3),'median paired delta',np.median(delta,axis=0).round(3),'worse', (delta>0).sum(axis=0),'gate',bool(np.all(med[1]<=med[0]+1)))
