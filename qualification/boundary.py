"""Retrospective single-transition test, separate from the ten-frame holdout."""
from reference import match
from bridge import *
import sys,subprocess,shutil
t=np.loadtxt('frames')[:,0]
here=Path(__file__).resolve().parent
names=[('original',Path('original/orb.txt'))]+[(r.name,r/'pose-1.txt') for r in sorted(Path('data').glob('audit-*'))]
out={}
for name,path in names:
    shutil.copyfile(path,'orb.txt')
    if name!='original':
        assert (path.parent/'frames').read_bytes()==Path('frames').read_bytes()
    for script in ('predict.py','predict-laser.py'):
        src=(here/script).read_text()
        assert src.count('for lag in (10,30):')==1
        subprocess.run([sys.executable,'-c',src.replace('for lag in (10,30):','for lag in (1,):')],check=True)
    def read(f):
        return {r[3]:r for r in json.loads(Path(f).read_text()) if r[:2]==['orb',1]}
    w=read('predictions.json')
    l=read('laser.json')
    out[name]=[]
    for j,a in w.items():
        if j==572 or a[4]>500 or a[5]>30:
            b=l[j]
            out[name].append([j,a[4:6],a[6:],b[6:]])
Path('boundaries.json').write_text(json.dumps(out))
g=match(t,np.loadtxt('truth.txt'))
for name,rows in out.items():
    for j,raw,w,l in rows:
        truth=mag(rel(g[j-1],g[j])) if j-1 in g and j in g else None
        print('EDGE',name,j,'dt',round(t[j]-t[j-1],6),'raw',raw,'wheel',w,'laser',l,'ref',truth)
