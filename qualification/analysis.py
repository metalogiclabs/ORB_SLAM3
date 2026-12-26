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
    assert len(a)==len(b)==len(common)==692
    groups[int(block)].append((*score(a[i]),*score(b[j])))
assert set(groups)==set(range(8))
# One bit per support count (one, two, or three), set to withhold at
# boundaries only. Gate median ATE and ten-frame travel RMSE per policy.
table=[]
for k in range(8):
    assert len(groups[k])==4
    row=np.median(np.array(groups[k]),axis=0)
    vals=[round(row[i]*1000) for i in [1,2,4,5]]
    print('MICRONS',k,vals)
    table.append(vals)
with open('Empirical.lean','w') as f:
    print('import Std',file=f)
    print('def panel : List (Nat × Nat × Nat × Nat) := [',file=f)
    print(',\n'.join('  '+str(tuple(map(int,row))) for row in table),file=f)
    print(r"""]
def passes (k : Fin 8) : Bool :=
  let (a,b,c,d) := panel[k.val]!
  decide (c ≤ a + 1000 ∧ d ≤ b + 1000)
theorem minimal : passes 2 = true ∧
    ∀ k : Fin 8, passes k = true → k.val % 4 ≥ 2 := by decide
#print axioms minimal
""",file=f)
