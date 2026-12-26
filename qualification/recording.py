from pathlib import Path
import os,sys,subprocess,numpy as np
import random,shutil
series,seq,block=('1','rpy','0')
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

import cv2
assert len(idx)==694
totals=np.zeros((2,9),dtype=np.int64)
for frame,i in enumerate(idx):
    img=cv2.imread(str(root/b[d[i]][1]),cv2.IMREAD_UNCHANGED)
    assert img.dtype==np.uint16 and img.shape==(480,640)
    z=img.reshape(240,2,320,2).transpose(0,2,1,3).reshape(240,320,4)
    k=(z>0).sum(axis=2)
    boundary=cv2.erode((k>0).astype('uint8'),None)==0
    withheld=boundary & (k==2)
    lo=np.where(z==0,65535,z).min(axis=2)
    hi=z.max(axis=2)
    near=(z>0)&(z<=10000)
    far=z>10000
    assert np.array_equal(near.any(axis=2),(lo<=10000)&(k>0))
    assert np.array_equal(far.any(axis=2),hi>10000)
    both=(lo<=10000)&(hi>10000)
    vals=np.array([k.size,(k==0).sum(),(k==2).sum(),withheld.sum(),
        (withheld&(hi<=10000)).sum(),(withheld&(lo>10000)).sum(),
        (withheld&both).sum(),both.sum(),int((withheld&both).any())])
    assert vals[3]==sum(vals[4:7])
    totals[0]+=vals
    if 38<=frame<=48: totals[1]+=vals
for name,row in zip(['all','frames38to48'],totals):
    print(name,dict(zip('blocks empty two withheld near_only far_only mixed_withheld mixed_all frames_mixed_withheld'.split(),map(int,row))))
