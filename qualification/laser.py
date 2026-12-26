"""Laser-only consecutive scan registration. No wheel initialization."""
import numpy as np, math
from scipy.spatial import cKDTree
from rosbags.highlevel import AnyReader
from pathlib import Path

def cloud(m):
    a=m.angle_min+np.arange(len(m.ranges))*m.angle_increment
    d=np.asarray(m.ranges)
    k=(d>max(.15,m.range_min))&(d<min(12,m.range_max))&np.isfinite(d)
    return np.column_stack((d[k]*np.cos(a[k]),d[k]*np.sin(a[k])))

def icp(a,b):
    tree=cKDTree(b)
    R=np.eye(2); v=np.zeros(2)
    for _ in range(35):
        p=a@R.T+v
        dist,ind=tree.query(p)
        valid=np.flatnonzero((dist<.2)&(ind>0)&(ind<len(b)-1))
        k=ind[valid]
        diff=b[k+1]-b[k-1]
        length=np.linalg.norm(diff,axis=1)
        use=(length>.005)&(length<.4)
        n=diff[use][:,[1,0]]*[-1,1]/length[use,None]
        x=p[valid[use]]
        res=((b[k[use]]-x)*n).sum(axis=1)
        if len(res)<50:return
        keep=abs(res)<=max(.012,np.quantile(abs(res),.8))
        A=np.column_stack((n,n[:,1]*x[:,0]-n[:,0]*x[:,1]))[keep]
        step,_,rank,s=np.linalg.lstsq(A,res[keep],rcond=None)
        if rank<3 or s[-1]<.005*s[0]:return
        c,h=math.cos(step[2]),math.sin(step[2])
        inc=np.array([[c,-h],[h,c]])
        R=inc@R
        v=inc@v+step[:2]
        if np.linalg.norm(step)<1e-5:break
    if np.median(abs(res))>.035:return
    return R,v

R=np.eye(2); pos=np.zeros(2); prev=None; segment=0
reported=False
with AnyReader([Path('/tmp/data.bag')]) as reader, open('laser.txt','w') as out:
    cs=[c for c in reader.connections if c.msgtype.endswith('/LaserScan')]
    assert len(cs)==1
    for c,t,b in reader.messages(connections=[*cs]+[c for c in reader.connections if c.msgtype.endswith('/Odometry')]):
        m=reader.deserialize(b,c.msgtype)
        if c not in cs:
            if not reported:
                print('ODOMETRY',c.topic,c.callerid if hasattr(c,'callerid') else c.ext,m.header.frame_id,m.child_frame_id)
                reported=True
            continue
        stamp=m.header.stamp
        time=stamp.sec+stamp.nanosec*1e-9
        now=cloud(m)
        if prev is not None:
            f=icp(now,prev); rev=icp(prev,now)
            if f is None or rev is None or np.linalg.norm(f[0]@rev[1]+f[1])>.015 or np.linalg.norm(f[0]@rev[0]-np.eye(2))>.015:
                segment+=1
            else:
                pos+=R@f[1]
                R=R@f[0]
        yaw=math.atan2(R[1,0],R[0,0])
        print(time,*pos,0,0,0,math.sin(yaw/2),math.cos(yaw/2),segment,file=out)
        prev=now
print('LASER breaks',segment)
