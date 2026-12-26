from pathlib import Path
import os,sys,subprocess,numpy as np
import random,shutil
series,seq,block=os.environ['CASE'].split('-')
root=Path('/tmp/rgbd_dataset_freiburg'+series+'_'+seq)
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
Path('/tmp/real.yaml').write_text(Path(f'Examples/RGB-D/TUM{series}.yaml').read_text()+'\nCamera.newWidth: 320\nCamera.newHeight: 240\n')
order=[0,1]* (1 if series=='2' else 2)
random.Random(102400+int(block)).shuffle(order)
for rep,first in enumerate(order):
   for version in (('base','fix') if first==0 else ('fix','base')):
    shutil.copyfile('/tmp/'+version+'.so','lib/libORB_SLAM3.so')
    path=f'{series}-{seq}-{block}-{rep}-{first}-{version}.txt'
    subprocess.run(['build/metric','/tmp/frames',path],check=True,timeout=240,stdout=subprocess.DEVNULL)
    p=np.loadtxt(path)
    assert len(p)==len(idx) and np.isfinite(p).all()
    keep=[j for j,i in enumerate(idx) if i in g and p[j,1]==2]
    x=p[keep,2:5]; y=np.array([c[g[idx[j]]][1:4] for j in keep],float)
    np.savetxt(path+'.pairs',np.column_stack([keep,x,y,p[keep,5:]]),fmt='%.10g')
    assert len(keep)>11
    x-=x.mean(0);y-=y.mean(0)
    u,_,v=np.linalg.svd(x.T@y)
    u[:,-1]*=np.sign(np.linalg.det(u@v))
    err=np.linalg.norm(x@u@v-y,axis=1)
    mask=np.diff(np.array(keep),n=1)
    valid=np.array(keep)[10:]-np.array(keep)[:-10]==10
    step=lambda a:np.linalg.norm(a[10:]-a[:-10],axis=1)[valid]
    print('LAG',path,1000*np.mean((step(x)-step(y))**2)**.5,flush=True)
    print('RESULT',path,len(idx),sum(p[:,1]==2),len(keep),np.sqrt(np.mean(err**2)),np.quantile(err,.95),flush=True)
