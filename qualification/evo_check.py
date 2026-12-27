"""Check the unmodified CLI against direct sensor-frame arithmetic."""
from pathlib import Path
import io, csv, sys, subprocess, tempfile, contextlib, runpy
import numpy as np
from scipy.spatial.transform import Rotation

script = "contrib/paired_rpe.py"
tmp = tempfile.TemporaryDirectory()
root = Path(tmp.name)
files = [str(root / n) for n in ("map", "odom")]
def run(a,b,real=False):
    for f,rows in zip(files,(a,b)):
        np.savetxt(f,rows,fmt="%.17g")
    argv = [script,*files]
    if real:
        out = subprocess.check_output([sys.executable,*argv],text=True)
    else:
        sys.argv = argv
        with contextlib.redirect_stdout(io.StringIO()) as stream:
            runpy.run_path(script,run_name="__main__")
        out = stream.getvalue()
    reader = csv.reader(io.StringIO(out))
    assert next(reader)==["start","end","map_m","odom_m","rpe_m","rpe_deg"]
    return np.array([[float(s) if s else np.nan for s in row] for row in reader])

def line(t,x):
    return [t,x,0,0,0,0,0,1]
a=[line(i,x) for i,x in enumerate([0,.1,4.2,4.3])]
b=[line(i,i/10) for i in range(4)]
np.testing.assert_allclose(run(a,b,True)[:,2:],[[.1,.1,0,0],[4.1,.1,4,0],[.1,.1,0,0]],atol=1e-12)
np.testing.assert_allclose(run(a,a)[:,4:],0,atol=1e-12)
# Equal lengths, opposite directions, 90 degree heading discrepancy.
c=[line(0,0),line(1,-.1)]
c[1][-2:]=[2**-.5,2**-.5]
np.testing.assert_allclose(run(c,b[:2])[0,2:],[.1,.1,.2,90],atol=1e-12)
m=run(a,[b[0],b[2],b[3]])
assert len(m)==3 and np.isnan(m[:2,3:]).all() and np.isfinite(m[2]).all()
for wrong in [[b[0],b[0]],b[::-1],[line(0,np.inf),b[1]],[line(np.inf,0),b[1]],[b[0],[1,0,0,0,0,0,0,0]]]:
    try: run(wrong,b)
    except SystemExit as e: assert e.code==2
    else: raise AssertionError(wrong)
print("controls passed")

def matrix(row):
    T=np.eye(4)
    if len(row)==7:
        T[:3,:3]=Rotation.from_quat(row[3:]).as_matrix()
        T[:3,3]=row[:3]
    else:
        T[:3]=row.reshape(3,4)
        T[:3,:3]=Rotation.from_matrix(T[:3,:3]).as_matrix()
    return T
def tum(t,T):
    return [t,*T[:3,3],*Rotation.from_matrix(T[:3,:3]).as_quat()]

def evaluate(folder,engine):
    orb=engine=="ORB"
    lines=(folder/("rtab-live.txt" if not orb else "orb.txt" if folder.name.startswith("frozen") else "pose-1.txt")).read_text().splitlines()
    rows=[np.fromstring(l,sep=" ") for l in lines]
    steps=np.loadtxt(folder/"steps.txt") if orb else None
    if orb: assert np.array_equal(steps[:,0],[r[0] for r in rows])
    poses={i:matrix(r[2:] if orb else r[2:14]) for i,r in enumerate(rows) if r[1]==(2 if orb else 1)}
    odoms={} if orb else {i:matrix(rows[i][14:]) for i in poses}
    idx=[i for i in poses if i-1 in poses and (not orb or steps[i,1]==1)]
    assert idx
    observed=[]; want=[]
    segments=np.split(idx,np.where(np.diff(idx)!=1)[0]+1)
    longest=max(segments,key=len)
    for seq in segments:
        k=seq[0]-1
        O=np.eye(4) if orb else odoms[k]
        p=[tum(rows[k][0],poses[k])]; o=[tum(rows[k][0],O)]
        for i in seq:
            A,B=poses[i-1],poses[i]
            if orb:
                D=matrix(steps[i,2:])
                O=O@D
            else:
                O=odoms[i]
                D=np.linalg.solve(odoms[i-1],O)
            p.append(tum(rows[i][0],B)); o.append(tum(rows[i][0],O))
            # Compute directly in the previous body axes, without evo.
            v=A[:3,:3].T@(B[:3,3]-A[:3,3])
            w=D[:3,3]
            rot=A[:3,:3].T@B[:3,:3]@D[:3,:3].T
            angle=np.degrees(np.arctan2(np.linalg.norm(rot-rot.T)/np.sqrt(2),np.trace(rot)-1))
            want.append([rows[i-1][0],rows[i][0],np.linalg.norm(v),np.linalg.norm(w),np.linalg.norm(v-w),angle])
        data=run(p,o)
        observed.extend(data)
        if seq is longest and folder.name in ("step-360-b","frozen-cafe1-2"):
            import zipfile
            for col,rel in [(4,"trans_part"),(5,"angle_deg")]:
                dest=root/f"{folder.name}-{engine}-{rel}.zip"
                subprocess.run(["evo_rpe","tum",files[1],files[0],"--pose_relation",rel,
                                "--all_pairs","--save_results",str(dest)],check=True)
                with zipfile.ZipFile(dest) as z:
                    vals=np.load(io.BytesIO(z.read("error_array.npy")))
                np.testing.assert_allclose(data[:,col],vals,atol=1e-8,rtol=0)
                print("CLI",folder.name,engine,rel,len(vals),"passed")
    x=np.array(observed); y=np.array(want)
    assert np.array_equal(x[:,:2],y[:,:2])
    np.testing.assert_allclose(x[:,2:],y[:,2:],rtol=0,atol=1e-8)
    print("RESULT",folder.name,engine,len(idx),"excluded",len(rows)-1-len(idx),"max abs diff",abs(x-y).max(axis=0),"peak",x[x[:,4].argmax(),2:])
    if folder.name=="step-360-b":
        hit=x[idx.index(572),2:]
        print("MERGE",hit)
        np.testing.assert_allclose(hit[:2],[3.8867,.0509],atol=.0001,rtol=0)
    return len(idx)
dirs=sorted(Path("../traces").glob("frozen-*"))
step=sorted(Path("../traces").glob("step-*"))
assert len(dirs)==3 and len(step)==4
assert sum(evaluate(d,"ORB") for d in step)==5389
for name in ["ORB","RTAB"]:
    print("TOTAL",name,sum(evaluate(d,name) for d in dirs))
