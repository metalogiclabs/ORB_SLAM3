"""Read the C++ output, validate against the tracker trace, seal transforms then score."""
import sys
from bridge import *
from reference import match
def predict(root):
    p=np.loadtxt(root/'pose-1.txt')
    s=np.loadtxt(root/'steps.txt')
    ts=np.loadtxt(root/'frames')[:,0]
    assert len(p)==len(s)==len(ts) and np.all(p[:,0]==s[:,0]) and max(abs(ts-p[:,0]))<2e-6
    rows=trace(root/'trace-1.log')
    pose={i:mat(a[2:]) for i,a in enumerate(p) if a[1]==2}
    step={}
    for i in np.flatnonzero(s[:,1]):
        assert i-1 in pose and i in pose and ts[i]>ts[i-1]
        r,events=rows[round(ts[i],6)]
        T=mat(s[i,2:])
        discrepancy=mag(rel(T,rel(mat(r[7:]),pose[i])))
        assert discrepancy[0]<.05 and discrepancy[1]<.005, (i,discrepancy)
        step[i]=T
        raw=mag(rel(pose[i-1],pose[i]))
        if raw[0]>500 or raw[1]>30 or events or i==572:
            print('DETAIL',root.name,i,'raw/step',np.round([raw,mag(T)],3).tolist(),r[1:7].astype(int).tolist(),events)
    print('CHECK',root.name,'valid/adjacent/frames',len(step),sum(i-1 in pose for i in pose),len(ts))
    out=[]
    for lag in (1,10):
        for i in pose:
            j=i+lag
            if j not in pose: continue
            A=rel(pose[i],pose[j])
            B=np.eye(4)
            for k in range(i+1,j+1):
                if k not in step:
                    B=None
                    break
                B=B@step[k]
            out.append([i,j,A.tolist(),None if B is None else B.tolist()])
    return out

def score(name,rows):
    t=np.loadtxt(Path('data')/name/'frames')[:,0]
    g=match(t,np.loadtxt('truth.txt'))
    out=[]
    for i,j,a,b in rows:
        if i not in g or j not in g:continue
        gt=rel(g[i],g[j])
        def errors(m):
            return [*abs(np.array(mag(gt))-mag(m)),*mag(rel(gt,m))]
        out.append([i,j,*errors(np.array(a)),*(errors(np.array(b)) if b else [np.nan]*4)])
    z=np.array(out)
    np.savetxt(name+'.csv',z,delimiter=',',header='i,j,raw_mm,raw_deg,raw_rpe_mm,raw_rpe_deg,step_mm,step_deg,step_rpe_mm,step_rpe_deg')
    limit=np.array([50,5,50,5])
    for lag in (1,10):
        u=z[z[:,1]-z[:,0]==lag]
        ok=np.isfinite(u).all(axis=1)
        r=u[ok,2:6]; s=u[ok,6:]
        assert len(r)
        print('RESULT',name,lag,'complete/scored',len(r),len(u),'excluded bad',(u[~ok,2:6]>limit).sum(0).tolist())
        for label,a,b in [('raw',r,s),('step',s,r)]:
            print('METRIC',name,lag,label,'bad', (a>limit).sum(0).tolist(),'unique',((a>limit)&(b<=limit)).sum(0).tolist(),'rms',np.sqrt((a*a).mean(0)).round(2).tolist(),'max',a.max(0).round(2).tolist())
        if lag==1:
            for row in u[(u[:,2]>500)|(u[:,3]>30)|(u[:,1]==572)]:
                print('ERRORS',name,row.round(2).tolist())
if sys.argv[1]=='predict':
    roots=sorted(Path('data').glob('step-*'))
    assert len(roots)==2
    Path('pred.json').write_text(json.dumps({r.name:predict(r) for r in roots},allow_nan=False))
else:
    for name,p in json.loads(Path('pred.json').read_text()).items(): score(name,p)
