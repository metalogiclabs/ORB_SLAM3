"""No reference poses. Compare only motion of a common rigid point."""
from physical import samples, mat, np, math, Path, json, repair

def at_center(x, r, sign):
    return {i: v[1:4] + mat(v[1:8])[:3,:3] @ (sign*r) for i,v in x.items()}

def chord(x,i,j):
    return 1000*float(np.linalg.norm(x[i]-x[j]))

def prepare():
    cal=json.loads(Path('extrinsics.json').read_text())
    camera=mat(cal['d400_color'])
    W=camera[:3,3]
    L=np.linalg.solve(mat(cal['laser']),camera)[:3,3]
    budgets=[20+2000*float(np.linalg.norm(r[:2]))*math.sin(math.pi/180) for r in (W,L)]
    print('LEVER',W,L,budgets)
    times=np.loadtxt('frames')[:,0]
    wheel=samples(times,'wheel.txt');laser=samples(times,'laser.txt')
    pos={k:(at_center(wheel,W,k),at_center(laser,L,k)) for k in (1,-1)}
    rows=json.loads(Path('decisions.json').read_text())
    out={}
    for name,series in rows.items():
        out[name]=[]
        for i,j,d,local,w,l,ew,el,*_ in series:
            if w is None or l is None:continue
            def lengths(k):
                return [chord(x,i,j) for x in pos[k]]
            cases={'old':[w,l,ew,el],'geometry':lengths(1)+[ew,el],
                   'budget':[w,l,*budgets],'full':lengths(1)+budgets,
                   'reversed':lengths(-1)+budgets}
            answers={key:vals+repair(d,d,*vals) for key,vals in cases.items()}
            out[name].append([i,j,d,answers])
    Path('offset.json').write_text(json.dumps(out,allow_nan=False))

if __name__=='__main__':prepare()
