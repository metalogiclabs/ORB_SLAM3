"""Consumer of global poses and optional local steps. Experimental policy for Pioneer."""
from bridge import *
def select(raw,step):
    # raw = shift @ step. Large physical motion by itself is never a reason to switch.
    mm,deg=mag(raw@np.linalg.inv(step))
    return mm>500 or deg>30

def gate(rows):
    change={}
    for i,j,A,B in rows:
        if j==i+1 and B is not None:
            change[j]=select(np.array(A),np.array(B))
    edges={j:np.array(B if change[j] else A) for i,j,A,B in rows if j==i+1 and j in change}
    out=[]
    for i,j,A,B in rows:
        if B is None:
            out.append([i,j,A,None])
            continue
        val=A
        if any(change[k] for k in range(i+1,j+1)):
            T=np.eye(4)
            for k in range(i+1,j+1): T=T@edges[k]
            val=T.tolist()
        out.append([i,j,A,val])
    print('SWITCH', [k for k,b in change.items() if b])
    return out
if __name__=='__main__':
    for a,b in [(1,0),(0,1),(1,1),(0,0)]:
        x=np.eye(4); x[0,3]=a
        y=np.eye(4); y[0,3]=b
        assert select(x,y)==(a!=b)
    src=json.loads(Path('pred.json').read_text())
    Path('pred.json').write_text(json.dumps({k:gate(v) for k,v in src.items()},allow_nan=False))
