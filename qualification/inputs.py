"""Associate only RGB and depth timestamps. No pose references."""
from pathlib import Path
import sys

seq=sys.argv[1]
root=Path('/tmp/rgbd_dataset_freiburg2_pioneer_'+seq)
def read(k):
    return [l.split() for l in (root/(k+'.txt')).read_text().splitlines()
            if l.strip() and not l.startswith('#')]
def match(a,b):
    pairs=sorted((abs(float(x[0])-float(y[0])),i,j)
                 for i,x in enumerate(a) for j,y in enumerate(b)
                 if abs(float(x[0])-float(y[0]))<.02)
    m={}; used=set()
    for _,i,j in pairs:
        if i not in m and j not in used:
            m[i]=j; used.add(j)
    return m
if __name__=='__main__':
    a,b=read('rgb'),read('depth')
    d=match(a,b)
    dest=Path('/tmp/input')/root.name
    with open('frames','w') as out:
        for i,j in sorted(d.items()):
            print(a[i][0], b[j][0], file=out)
            for k,t in [('rgb',a[i]),('depth',b[j])]:
                p=dest/(k+'_sync')
                p.mkdir(parents=True,exist_ok=True)
                (p/(a[i][0]+'.png')).symlink_to(root/t[1])
    print('Associated',len(d))
    with open('/tmp/list','w') as out:
        for i,j in sorted(d.items()):
            print(a[i][0],root/a[i][1],root/b[j][1],file=out)
