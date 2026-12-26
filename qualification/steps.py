"""Independent displacement estimates from raw full-resolution RGB-D.
No trajectory, ground truth, sequence identity or model labels required.
"""
import cv2 as cv
import numpy as np
import sys
from functools import lru_cache
cv.setNumThreads(1)
K=np.array([[517.3,0,318.6],[0,516.5,255.3],[0,0,1.]])
D=np.array([0.2624,-0.9531,-0.0054,0.0026,1.1633])
frames=[l.split()[0] for l in open('frames')]
@lru_cache(maxsize=14)
def image(i):
    files=[sys.argv[1]+'/'+kind+'_sync/'+frames[i]+'.png' for kind in ('rgb','depth')]
    gray=cv.imread(files[0],0)
    depth=cv.imread(files[1],-1)
    assert gray.shape==depth.shape==(480,640)
    return gray,depth
def fit(i,j):
    cv.setRNGSeed(82)
    x,z=image(i); y,_=image(j)
    p=cv.goodFeaturesToTrack(x,700,0.008,9)
    if p is None or len(p)<40:return -1
    q,a,_=cv.calcOpticalFlowPyrLK(x,y,p,None,winSize=(25,25),maxLevel=4)
    r,b,_=cv.calcOpticalFlowPyrLK(y,x,q,None,winSize=(25,25),maxLevel=4)
    u,v=np.rint(p[:,0]).astype(int).T
    depth=z[v,u].astype(float)/5000
    mask=(a[:,0]>0)&(b[:,0]>0)&(np.linalg.norm((p-r)[:,0],axis=1)<1)&(depth>.3)&(depth<6)
    if mask.sum()<40:return -1
    ray=cv.undistortPoints(p[mask],K,D).reshape(-1,2)
    xyz=np.column_stack((ray,np.ones(len(ray))))*depth[mask,None]
    ok,rot,t,inliers=cv.solvePnPRansac(xyz,q[mask],K,D,iterationsCount=150,
        reprojectionError=2.5,confidence=.999,flags=cv.SOLVEPNP_EPNP)
    if not ok or len(inliers)<max(30,0.45*len(xyz)):return -1
    ii=inliers[:,0]
    rot,t=cv.solvePnPRefineLM(xyz[ii],q[mask][ii],K,D,rot,t)
    T=np.eye(4)
    T[:3,:3]=cv.Rodrigues(rot)[0]
    T[:3,3]=t.ravel()
    return T

if __name__=='__main__':
    def step(i,j):
        m=fit(i,j)
        return m if isinstance(m,np.ndarray) else np.full((4,4),np.nan)
    moves=np.array([[step(i,i+1),step(i+1,i)] for i in range(len(frames)-1)])
    print('Steps',moves.shape,'failed',np.isnan(moves[:,:,0,0]).sum())
    np.save('steps.npy',moves)
