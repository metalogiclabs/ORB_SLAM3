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
for engine,rows in json.loads(Path('decisions.json').read_text()).items():
    C=Counter();out=[]
    for i,j,raw,d,w,l,ew,el,alarm,mid,cert,radius,state in rows:
        C['pairs']+=1
        if i not in g or j not in g:
            C['unmatched']+=1
            C['unmatchedAlarm']+=int(alarm)
            continue
        gt=math.dist(g[i],g[j])
        bad=lambda x: int(abs(x-gt)>50)
        C['scored']+=1;C['rawBad']+=bad(raw)
        if d is None:C['noLocal']+=1
        else:
            C['priorBad']+=bad(d)
            C['priorNew']+=bad(d)*(1-bad(raw))
        if w is None or l is None:C['missing']+=1
        else:
            C['bothFail']+=int(abs(gt-w)>ew and abs(gt-l)>el)
            if abs(w-l)<=50:
                C['control']+=1;C['controlBad']+=bad((w+l)/2)
        if alarm:
            C['alarm']+=1;C['falseAlarm']+=1-bad(raw)
            if cert is not None:
                C['bound']+=1;C['boundBad']+=bad(cert)
            if mid is not None:
                C['proposed']+=1;C['proposalBad']+=bad(mid)
                C['fixedRaw']+=bad(raw)*(1-bad(mid))
                C['newRaw']+=(1-bad(raw))*bad(mid)
                if d is not None:C['newLocal']+=(1-bad(d))*bad(mid)
            if state in ('in','?'):
                C['disappeared']+=1
                if bad(d):
                    C['target']+=1
                    if mid is not None:
                        C['attempt']+=1;C['resolved']+=1-bad(mid)
            print('ALARM',engine,i,j,*[None if a is None else round(a,2) for a in (raw,d,w,l,mid,cert,gt)],state)
        out.append([i,j,gt,raw,d,mid,cert])
    print('SCORE',engine,json.dumps(dict(C),sort_keys=True))
    assert C['scored']>0
    Path(engine+'-score.json').write_text(json.dumps(out))
