"""No reference poses. Input rows are frame id and estimated xyz."""
import numpy as np
from pathlib import Path
import json
def verdict(x,u,v):
    if min(u,v)<0 or not np.isfinite([x,u,v]).all() or abs(u-v)>20:
        return 'unknown'
    if x>max(u,v)+70 or x<min(u,v)-70:return 'alarm'
    if abs(x-u)<=30 and abs(x-v)<=30:return 'inside'
    return 'unknown'
def main():
    frames=np.loadtxt('frames')[:,0]
    refs=np.loadtxt('motion.txt')
    assert np.array_equal(refs[:,0],np.arange(len(frames)-10))
    output=[]
    for path in sorted(Path('poses').glob('*.xyz')):
        trajectory=np.loadtxt(path,ndmin=2)
        assert trajectory.shape[1]==4
        pts={int(t):p for t,*p in trajectory}
        assert len(pts)==len(trajectory)
        for k,u,v in refs:
            i=int(k)
            if i in pts and i+10 in pts:
                x=float(1000*np.linalg.norm(np.subtract(pts[i],pts[i+10])))
                output.append([path.name,i,x,u,v,verdict(x,u,v)])
    assert output
    Path('decisions.json').write_text(json.dumps(output,allow_nan=False))
if __name__=='__main__':main()
