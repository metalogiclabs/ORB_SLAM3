"""Freeze decisions before labels. Each query is charged on first use.
Solves minimax excess cost versus the cheapest sufficient subset."""
from itertools import product,permutations
import json,numpy as np,sys
from pathlib import Path
from decide import verdict
Q=('E','C','I')
V=('inside','alarm','unknown')
worlds=list(product(V,repeat=3))
def answer(w):
    for v in V[:2]:
        if w.count(v)>=2:return v
    return 'unknown'
def closure(mask):return mask|2 if mask&4 else mask
def cost(mask):
    return 2*(mask&1)+(41 if mask&4 else 20 if mask&2 else 0)
def determined(w,mask):
    return len({answer(y) for y in worlds if all(y[i]==w[i] for i in range(3) if closure(mask)>>i&1)})==1
opt={w:min(cost(m) for m in range(8) if determined(w,m)) for w in worlds}
def solve(wset,mask):
    if len({answer(w) for w in wset})==1:
        return (max(cost(mask)-opt[w] for w in wset),{'answer':answer(wset[0])})
    choices=[]
    for i,q in enumerate(Q):
        if mask>>i&1:continue
        nxt=closure(mask|1<<i)
        def key(w):return '/'.join(w[j] for j in range(3) if nxt>>j&1)
        children={k:solve([w for w in wset if key(w)==k],nxt) for k in sorted(set(map(key,wset)))}
        choices.append((max(z[0] for z in children.values()),cost(nxt),q,
            {'next':q,'branches':{k:z[1] for k,z in children.items()}}))
    best=min(choices,key=lambda z:z[:3])
    return best[0],best[3]
regret,tree=solve(worlds,0)
def query(read):
    node=tree;mask=0;route='';r={}
    while 'next' in node:
        i=Q.index(node['next']);route+=Q[i]
        mask=closure(mask|1<<i)
        for j in range(3):
            if mask>>j&1 and j not in r:r[j]=read(j)
        node=node['branches']['/'.join(r[j] for j in sorted(r))]
    return node['answer'],cost(mask),route
for w in worlds:
    a,c,r=query(w.__getitem__)
    assert a==answer(w) and c-opt[w]<=regret
assert regret==2
if __name__=='__main__':
    Path('policy.json').write_text(json.dumps([regret,tree],indent=1))
    refs=np.loadtxt('motion.txt')
    extra=json.load(open('estimates.json'))
    out=[]
    for p in sorted(Path('poses').glob('*.xyz')):
        pts={int(t):np.array(x) for t,*x in np.loadtxt(p,ndmin=2)}
        for i in sorted(pts):
            if i+10 not in pts:continue
            x=1000*np.linalg.norm(pts[i+10]-pts[i])
            def read(j):
                if j==0:
                    assert refs[i,0]==i
                    return verdict(x,*refs[i,1:])
                return verdict(x,*extra.get(str(i),{}).get(('chain','inertial')[j-1],[-1,-1]))
            a,c,r=query(read)
            out.append([p.stem,i,x,a,c,r])
    assert set(x[0] for x in out)=={'orb','rtab'}
    Path('frozen.json').write_text(json.dumps(out,allow_nan=False))
    print('Minimax excess',regret,'windows',len(out))
