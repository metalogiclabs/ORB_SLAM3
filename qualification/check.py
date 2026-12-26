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
    print(phase,args,rows[-1:] or p.stdout[-800:],flush=True)
    assert p.returncode==0 and len(rows)==9,p.stdout[-1400:]
    for i,(j,state,x,y,h,r) in enumerate(rows):
        truth=i*dx*z/500
        assert j==i and state==2 and r<.015,(args,rows)
        predicted=truth*(mask.bit_count()/4 if phase=="baseline" and s==2 else 1)
        assert math.dist((x,y,h),(predicted,0,0))<.025,(args,rows)
    return rows[-1][2]
for m in (15,1,3,7):
    trial(m,17,4,8,2,0)
trial(15,17,4,8,1,0)
if phase=="repaired":
    for m in range(1,16):
        trial(m,201,3,-6,2,1)
