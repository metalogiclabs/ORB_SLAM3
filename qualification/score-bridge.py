from bridge import *
from collections import Counter
def match(t,g):
    candidates=[]
    for i,x in enumerate(t):
        for k in np.flatnonzero(abs(g[:,0]-x)<.02):
            candidates.append((abs(g[k,0]-x),i,int(k)))
    out={}; used=set()
    for _,i,k in sorted(candidates):
        if i not in out and k not in used:
            out[i]=mat(g[k,1:8]); used.add(k)
    return out

out={}
for name,p in json.loads(Path('pred.json').read_text()).items():
    root=Path('data')/name[:-2]
    t=np.loadtxt(root/'frames')[:,0]
    g=match(t,np.loadtxt('truth.txt'))
    counts={}
    for lag in (1,10):
        rows=[]
        for i,j,r,c in p['predictions']:
            if j-i!=lag or i not in g or j not in g: continue
            truth=mag(rel(g[i],g[j]))
            rows.append([i,j,*truth,*r,*(c or [np.nan,np.nan])])
        z=np.array(rows)
        ok=z[np.isfinite(z).all(axis=1)]
        assert len(ok)>0
        d=abs(ok[:,2:4]-ok[:,4:6]); e=abs(ok[:,2:4]-ok[:,6:8])
        stats={'scored':len(z),'complete':len(ok),'unsupported':len(z)-len(ok)}
        for u,v,label in [(d,e,'raw'),(e,d,'step')]:
            stats[label]=dict(rms=np.sqrt((u**2).mean(axis=0)).round(3).tolist(),
              worst=u.max(axis=0).round(3).tolist(),bad=(u>[50,5]).sum(axis=0).tolist(),
              exclusive=((u>[50,5])&(v<=[50,5])).sum(axis=0).tolist())
        counts[lag]=stats
        print('SUMMARY',name,lag,stats)
        if '360' in name:
            for row in z[z[:,1]==572]: print('AT572',name,lag,row.round(3).tolist())
        np.savetxt(f'{name}-{lag}.csv',z,delimiter=',',header='i,j,ref_mm,ref_deg,raw_mm,raw_deg,step_mm,step_deg')
    out[name]=counts
Path('counts.json').write_text(json.dumps(out,indent=2))
