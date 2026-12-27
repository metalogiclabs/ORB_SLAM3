"""Reapply both existing sensor tests on exactly the supported native intervals."""
from pathlib import Path
from collections import Counter
from predict import decision
import numpy as np
import json,shutil,subprocess,sys
here=Path(__file__).resolve().parent
def classify(a,b):
    if a[9]==b[9]:return a[9]
    return '?'
def make():
    labels={}
    for name,rows in json.loads(Path('checked/pred.json').read_text()).items():
        root=Path('data')/name
        assert (root/'frames').read_bytes()==Path('frames').read_bytes()
        assert (root/'source.sha').read_bytes()==Path('input.sha').read_bytes()
        shutil.copyfile(root/'pose-1.txt','orb.txt')
        for script in ('predict.py','predict-laser.py'):
            subprocess.run([sys.executable,here/script],check=True)
        def read(f):
            return {(r[2],r[3]):r for r in json.loads(Path(f).read_text()) if r[:2]==['orb',10]}
        wheel=read('predictions.json')
        laser=read('laser.json')
        out=[]
        for i,j,A,B in rows:
            if j-i!=10:continue
            w=wheel[i,j]; l=laser[i,j]
            assert abs(w[4]-1000*np.linalg.norm(np.array(A)[:3,3]))<1e-4
            d=None if B is None else 1000*np.linalg.norm(np.array(B)[:3,3])
            p=classify(w,l)
            q=None
            if d is not None:
                u,v=[decision(d,r[6],r[8],50) for r in (w,l)]
                q=u if u==v else '?'
            out.append([i,j,p,q,w[4],d,w[6],l[6]])
        labels[name]=out
    Path('alarms.json').write_text(json.dumps(labels,allow_nan=False))
def score():
    for name,rows in json.loads(Path('alarms.json').read_text()).items():
        g={(int(r[0]),int(r[1])):r for r in np.loadtxt('checked/'+name+'.csv',delimiter=',')}
        c=Counter()
        for i,j,p,q,*obs in rows:
            if (i,j) not in g:continue
            r=g[i,j]
            if q is None:
                c['unsupported']+=1
                c['unsupportedAlarm']+=int(p=='out')
                continue
            c['paired']+=1
            for tag,lab,err in [('raw',p,r[2]),('step',q,r[6])]:
                assert np.isfinite(err)
                if lab=='out':
                    c[tag+'Alarm']+=1
                    c[tag+'False']+=int(err<=50)
                if lab=='in' and err>50:c[tag+'FalseInside']+=1
                if lab=='?':c[tag+'Unknown']+=1
            if p=='out' and q!='out':
                c['cleared']+=1
                c['clearedStillBad']+=int(r[6]>50)
            if q=='out' and p!='out':c['introduced']+=1
        print('RESULT',name,dict(c))
if sys.argv[1]=='make':make()
else:score()
