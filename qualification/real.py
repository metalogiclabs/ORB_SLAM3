from pathlib import Path
import os,sys,subprocess,numpy as np
seq=os.environ['SEQ']
root=Path('/tmp/rgbd_dataset_freiburg1_'+seq)
def read(k):
    return [l.split() for l in (root/(k+'.txt')).read_text().splitlines() if l.strip() and not l.startswith('#')]
def match(a,b):
    pairs=sorted((abs(float(x[0])-float(y[0])),i,j) for i,x in enumerate(a) for j,y in enumerate(b) if abs(float(x[0])-float(y[0]))<.02)
    m={}; used=set()
    for _,i,j in pairs:
        if i not in m and j not in used:
            m[i]=j; used.add(j)
    return m
a,b,c=map(read,['rgb','depth','groundtruth'])
d=match(a,b); g=match(a,c)
idx=sorted(d)
Path('/tmp/frames').write_text(''.join(f'{a[i][0]} {root/a[i][1]} {root/b[d[i]][1]}\n' for i in idx))
Path('/tmp/real.yaml').write_text(Path('Examples/RGB-D/TUM1.yaml').read_text()+'\nCamera.newWidth: 320\nCamera.newHeight: 240\n')
for rep in range(3):
    path=f'{seq}-{sys.argv[1]}-{rep}.txt'
    subprocess.run(['build/metric','/tmp/frames',path],check=True,timeout=180)
    p=np.loadtxt(path)
    assert len(p)==len(idx) and np.isfinite(p).all()
    keep=[j for j,i in enumerate(idx) if i in g and p[j,1]==2]
    x=p[keep,2:5]; y=np.array([c[g[idx[j]]][1:4] for j in keep],float)
    np.savetxt(path+'.pairs',np.column_stack([keep,x,y,p[keep,5:]]),fmt='%.10g')
    x-=x.mean(0);y-=y.mean(0)
    u,_,v=np.linalg.svd(x.T@y)
    u[:,-1]*=np.sign(np.linalg.det(u@v))
    err=np.linalg.norm(x@u@v-y,axis=1)
    print('RESULT',path,len(idx),sum(p[:,1]==2),len(keep),np.sqrt(np.mean(err**2)),np.quantile(err,.95),flush=True)
