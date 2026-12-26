from pathlib import Path
import numpy as np
out=Path('poses')
out.mkdir(exist_ok=True)
for p in Path('tracks').rglob('*.pairs'):
    # Only export index and estimated translation.
    np.savetxt(out/(p.name+'.xyz'),np.loadtxt(p,usecols=(0,1,2,3)),fmt='%.12g')
p=Path('trajectory.txt')
if p.exists():
    t=np.loadtxt('frames')[:,0]
    export=[]
    for stamp,x,y,z in np.loadtxt(p,usecols=(0,1,2,3),ndmin=2):
        i=np.argmin(abs(t-stamp))
        assert abs(t[i]-stamp)<.002,(i,t[i],stamp)
        export.append((i,x,y,z))
    np.savetxt(out/'rtab.xyz',export,fmt='%.12g')
print('Trajectories',len(list(out.glob('*.xyz'))))
