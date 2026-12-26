"""Motion inference without reference poses or trajectory identities.
Calibrate sensor axes once on rpy using visual consistency alone.
"""
import itertools,sys,json
from pathlib import Path
import numpy as np
from decide import verdict

def rotations():
    for p in itertools.permutations(range(3)):
        for s in itertools.product((-1,1),repeat=3):
            yield np.eye(3)[list(p)]*np.array(s)[:,None]

def load(folder):
    p=Path(folder)
    t=np.loadtxt(p/'frames')[:,0]
    a=np.loadtxt(p/'accel.txt')
    assert a.shape[1]==4 and np.all(np.diff(t)>0)
    a=a[np.argsort(a[:,0])]
    assert a[0,0]<t[0]+1 and a[-1,0]>t[-1]-1
    vals=np.column_stack([np.interp(t,a[:,0],u) for u in a[:,1:].T])
    print(folder,'median acceleration norm',np.median(np.linalg.norm(vals,axis=1)))
    M=np.load(p/'steps.npy')
    # Each relative transform takes coordinates in the later frame to the earlier.
    A=np.linalg.inv(M[:,0]); B=M[:,1]
    C=np.stack([A,B],axis=1)
    return t,vals,C

def contexts(t,vals,C):
    for i in range(5,len(t)-15):
        ix=slice(i-5,i+16)
        times=t[ix]-t[i-5]
        m=C[i-5:i+15]
        if not np.isfinite(m).all() or max(np.diff(times))>.1:continue
        poses=[np.stack([np.eye(4)]*2)]
        for step in m:poses.append(poses[-1]@step)
        P=np.array(poses)
        dt=np.diff(times)
        # Three average velocities between four successive endpoints.
        q=np.array([0,5,15,20])
        span=np.diff(times[q])
        mid=(times[q][1:]+times[q][:-1])/2
        w=(mid[1]-mid[0])/(mid[2]-mid[0])
        v=np.diff(P[q,:,:3,3],axis=0)/span[:,None,None]
        anchor=((1-w)*v[0]+w*v[2])*span[1]
        direct=v[1]*span[1]
        # Integrate unit acceleration samples (trapezoid), then remove
        # every constant and linear velocity term using the two flanks.
        eye=np.eye(21)
        def integrate(x):
            return np.vstack([np.zeros(21),np.cumsum((x[1:]+x[:-1])*dt[:,None]/2,axis=0)])
        response=np.diff(integrate(integrate(eye))[q],axis=0)/span[:,None]
        h=(response[1]-(1-w)*response[0]-w*response[2])*span[1]
        assert abs(h.sum())<1e-10
        yield i,direct,anchor,h[:,None,None,None]*P[:,:,:3,:3],vals[ix],np.roll(vals,len(vals)//2,axis=0)[ix]

def predict(context,matrix,shift=False):
    i,x,base,weights,a,b=context
    return base+np.einsum('tjkl,tl->jk',weights,(b if shift else a)@matrix.T)

def length(x):return np.linalg.norm(x,axis=1)*1000

if __name__=='__main__':
    if sys.argv[1]=='calibrate':
        ctx=list(contexts(*load('rpy')))
        def loss(m):
            return np.median([length(predict(c,m)-c[1]).mean() for c in ctx])
        results=sorted([(float(loss(m)),m.tolist()) for m in rotations()])
        print('axis calibration',results[:2])
        Path('axes.json').write_text(json.dumps(results))
        sys.exit()
    M=np.array(json.load(open('axes.json'))[0][1])
    ctx=list(contexts(*load('raw')))
    plans={}
    for c in ctx:
        i,x,base,_,_,_=c
        plans[i]={k:length(y).tolist() for k,y in
          [('chain',x),('flanks',base),('inertial',predict(c,M)),('shift',predict(c,M,True))]}
    assert plans
    Path('estimates.json').write_text(json.dumps(plans,allow_nan=False))
    out=[]
    for p in sorted(Path('poses').glob('*.xyz')):
        pts={int(t):np.array(x) for t,*x in np.loadtxt(p,ndmin=2)}
        for i in pts:
            if i+10 not in pts:continue
            x=1000*np.linalg.norm(pts[i+10]-pts[i])
            v={k:verdict(x,*r) for k,r in plans.get(i,{}).items()}
            # Consult the accelerometer whenever within-camera evidence
            # would otherwise make a decision. Require agreement.
            a=v.get('chain','unknown')
            for k in ['flanks','inertial','shift']:
                v['joint_'+k]=a if v.get(k)==a else 'unknown'
            out.append([p.name,i,x,v])
    assert out
    Path('pred.json').write_text(json.dumps(out,allow_nan=False))
