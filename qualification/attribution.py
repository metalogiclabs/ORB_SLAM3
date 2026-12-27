"""Scoring only. Convert the recorded reference frame to the RGB camera center."""
from pathlib import Path
from rosbags.highlevel import AnyReader
from scipy.spatial.transform import Rotation
import numpy as np,json,math
from collections import Counter
def matrix(t):
    v=t.translation; q=t.rotation
    M=np.eye(4)
    M[:3,3]=v.x,v.y,v.z
    M[:3,:3]=Rotation.from_quat([q.x,q.y,q.z,q.w]).as_matrix()
    return M
poses=[]; frames=set();cal={'base_link':np.eye(4)}
with AnyReader([Path('/tmp/data.bag')]) as r:
    for c,_,b in r.messages(connections=[c for c in r.connections if c.topic in ['/gt','/tf_static']]):
        for tf in r.deserialize(b,c.msgtype).transforms:
            a=tf.header.frame_id.strip('/'); z=tf.child_frame_id.strip('/')
            if c.topic=='/tf_static':
                if a=='base_link':cal[z]=matrix(tf.transform)
                continue
            s=tf.header.stamp
            frames.add((a,z))
            poses.append((s.sec+s.nanosec*1e-9,matrix(tf.transform)))
print('REFERENCE',frames,len(poses),list(cal))
assert len(frames)==1
child=next(iter(frames))[1]
offset=(np.linalg.inv(cal[child])@cal['d400_color'])[:,3]
t=np.loadtxt('frames')[:,0]
stamps=np.array([p[0] for p in poses])
g={}
for i,s in enumerate(t):
    k=np.argmin(abs(stamps-s))
    if abs(stamps[k]-s)<.02:g[i]=(poses[k][1]@offset)[:3]*1000
print('MATCH',len(g),len(t))
assert g

from scipy.interpolate import interp1d
from scipy.spatial.transform import Slerp
assert child=='base_link'
A=np.array([m for _,m in poses])
assert np.all(np.diff(stamps)>0)
xyz=interp1d(stamps,A[:,:3,3],axis=0)
rot=Slerp(stamps,Rotation.from_matrix(A[:,:3,:3]))
def at(u):
    return (xyz(u)+rot(u).apply(offset[:3]))*1000
base={i:A[np.argmin(abs(stamps-x)),:3,3]*1000 for i,x in enumerate(t)}
smooth={}
for ms in [-10,0,10]:
    z=t+ms*.001
    ids=np.flatnonzero((z>=stamps[0])&(z<=stamps[-1]))
    smooth[ms]=dict(zip(ids,at(z[ids])))
for engine,rows in json.loads(Path('offset.json').read_text()).items():
    count=Counter()
    archived={(r[0],r[1]):r[2] for r in json.loads(Path(engine+'-score.json').read_text())}
    for i,j,raw,cases in rows:
        if i not in g or j not in g:continue
        gt=math.dist(g[i],g[j])
        assert abs(archived[i,j]-gt)<1e-4
        baseD=math.dist(base[i],base[j])
        err=raw-gt
        bad=abs(err)>50
        if not bad:
            count['newBase']+=abs(raw-baseD)>50
            continue
        count['bad']+=1
        count['short']+=err<0
        count['baseWouldPass']+=abs(raw-baseD)<=50
        count['baseDiffOver50']+=abs(baseD-gt)>50
        count['lowTurn']+=abs(baseD-gt)<5
        if all(i in d and j in d for d in smooth.values()):
            vals=[math.dist(d[i],d[j]) for d in smooth.values()]
            count['allTimes']+=1
            count['interpBad']+=abs(vals[1]-raw)>50
            count['stableBad']+=all(abs(v-raw)>50 for v in vals)
        w,l,a,b,*_=cases['full']
        count['idealMiss']+=abs(err)<=50+max(a,b)
        count['idealHitButActualMiss']+=abs(err)>50+max(a,b) and not cases['full'][4]
        count['maskedBySharedSign']+=(w-gt)*err>0 and (l-gt)*err>0
        count['fullOnly']+=cases['full'][4] and not cases['budget'][4]
        count['budgetOnly']+=cases['budget'][4] and not cases['full'][4]
        count['withinOldMargins']+=abs(err)<=50+max(cases['old'][2:4])
        count['perfectlyDetectable']+=abs(err)>50+max(a,b)
        count['midPointPass']+=abs(.5*(w+l)-gt)<=50
    print('ATTRIBUTION',engine,dict(count))
