import subprocess, re, sys, math, pathlib
phase=sys.argv[1]
def trial(mask,seed,z,dx,s,fl):
    cfg=pathlib.Path("Examples/RGB-D/TUM1.yaml").read_text()
    for k,v in {"Camera1.fx":500.*s,"Camera1.fy":500.*s,"Camera1.cx":320.*s,"Camera1.cy":240.*s,
                "Camera.width":640*s,"Camera.height":480*s,"RGBD.DepthMapFactor":1. if fl else 1000.,
                "ORBextractor.nFeatures":1600,**{"Camera1."+k:0. for k in ("k1","k2","p1","p2","k3")}}.items():
        cfg,n=re.subn("^"+re.escape(k)+":.*$",k+": "+str(v),cfg,flags=re.M)
        assert n==1,k
    if s==2: cfg+="\nCamera.newWidth: 640\nCamera.newHeight: 480\n"
    pathlib.Path("/tmp/test.yaml").write_text(cfg)
    args=(mask,seed,z,dx,s,fl)
    p=subprocess.run(["build/metric",*map(str,args)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=90)
    rows=[list(map(float,l.split()[1:])) for l in p.stdout.splitlines() if l.startswith("POSE ")]
    print(phase,args,rows or p.stdout[-800:],flush=True)
    assert p.returncode==0 and len(rows)==9,p.stdout[-1400:]
    for i,(j,state,x,y,h,r) in enumerate(rows):
        truth=i*dx*z/500
        assert j==i and state==2 and r<.015,(args,rows)
        if phase=="baseline" and seed==17 and s==2:
            continue
        predicted=truth*(mask.bit_count()/4 if phase=="baseline" and s==2 else 1)
        assert math.dist((x,y,h),(predicted,0,0))<.025,(args,rows)
    return rows[-1][2]
# MathGraph consequential equivalence: infer classes from measured motion
# before examining which subset of the four sensor sites explains them.
from itertools import combinations
def discover(observed):
    classes = []
    for m, x in sorted(observed.items(), key=lambda item: item[1]):
        if not classes or x - observed[classes[-1][0]] > .05:
            classes.append([])
        classes[-1].append(m)
    print("native displacement classes", classes, flush=True)
    pairs = [(a,b) for a,b in combinations(observed,2)
             if abs(observed[a] - observed[b]) > .05]
    # Search all subsets and both raw bit patterns and summed validity.
    candidates = []
    for subset in range(16):
        for label, f in [('bits',int),('count',int.bit_count)]:
            code = {m:f(m & subset) for m in observed}
            if all(code[a]!=code[b] for a,b in pairs):
                candidates.append((len(set(code.values())),subset,label))
    print("minimum separating observation",min(candidates),"pairs",len(pairs),flush=True)
    assert min(candidates)==(4,15,'count') and len(classes)==4
    for m,x in observed.items():
        assert abs(x - .512*m.bit_count()/4)<.025
if phase=="baseline":
    discover({m:trial(m,17,4,8,2,0) for m in range(1,16)})
else:
    for m in (1,3,7,15):
        trial(m,17,4,8,2,0)
    for m in range(1,16):
        trial(m,201,3,-6,2,1)
trial(15,17,4,8,1,0)
# Equal corrupted depth (3 m), four distinct true depths. Independent
# scene, motion and collision-based oracle, for both versions.
for m,z in [(1,12),(3,6),(7,4),(15,3)]:
    x=trial(m,83,z,5,2,0)
    assert abs(x - (.24 if phase=="baseline" else .08*z))<.025
