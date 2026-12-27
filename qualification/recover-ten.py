from pathlib import Path
import numpy as np,json
t=np.loadtxt('original/frames')[:,0]
count=0
for name,rows in json.loads(Path('labels/alarms.json').read_text()).items():
    g={(int(r[0]),int(r[1])):r for r in np.loadtxt('checked/'+name+'.csv',delimiter=',')}
    for i,j,p,q,raw,d,w,l in rows:
        if p!='out' or q!='?' or (i,j) not in g: continue
        err=g[i,j][6]
        print('CASE',name,i,j,'bad' if err>50 else 'ok',*(round(z,2) for z in (raw,d,w,l,err,t[j]-t[i])))
        count+=err>50
print('COUNT',count)
