"""Check the unmodified CLI against direct sensor-frame arithmetic."""
from pathlib import Path
import io, csv, sys, subprocess, tempfile, contextlib, runpy
import numpy as np
from scipy.spatial.transform import Rotation

script = "contrib/paired_rpe.py"
tmp = tempfile.TemporaryDirectory()
root = Path(tmp.name)
files = [str(root / n) for n in ("map", "odom")]
from evo.cli import rpe, rpe_parser
from evo.tools import file_interface
trans,rot=[str(root/n) for n in ("trans.zip","rot.zip")]
parser=rpe_parser.parser()

def save(dest,rel,*options,real=False):
    Path(dest).unlink(missing_ok=True)
    args=["tum",files[1],files[0],"-r",rel,"--save_results",dest,"--silent",*options]
    if real: subprocess.run(["evo_rpe",*args],check=True)
    else: rpe.run(parser.parse_args(args))

def run(a,b,real=False):
    for f,rows in zip(files,(a,b)):
        np.savetxt(f,rows,fmt="%.17g")
    save(trans,"trans_part",real=real)
    save(rot,"angle_deg",real=real)
    argv = [script,trans,rot]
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
# Two clocks offset by 2 ms. Verify the old exact-union failure directly.
shifted=[line(i+.002,x) for i,x in enumerate([0,.1,4.2,4.3])]
table=run(shifted,b,True)
old=subprocess.check_output([sys.executable,"../qualification/paired_rpe.py",*files],text=True)
baseline=list(csv.reader(io.StringIO(old)))[1:]
assert len(baseline)==7 and all(not row[4] and not row[5] for row in baseline)
np.testing.assert_allclose(table,[[.002,1.002,.1,.1,0,0],[1.002,2.002,4.1,.1,4,0],[2.002,3.002,.1,.1,0,0]],atol=1e-12)
print("2ms offset: old 0/7 RPE rows; native associations 3/3 including 4m discrepancy")
def reject(t,r):
    sys.argv=[script,t,r]
    with contextlib.redirect_stdout(io.StringIO()) as stdout,contextlib.redirect_stderr(io.StringIO()) as err:
        try: runpy.run_path(script,run_name="__main__")
        except SystemExit as e: assert e.code==2
        else: raise AssertionError((t,r))
    assert not stdout.getvalue()
    print("Rejected",err.getvalue().splitlines()[-1])

reject(rot,trans)
other=str(root/"other.zip")
save(other,"angle_rad")
reject(trans,other)
save(other,"trans_part","--delta","2")
reject(other,rot)
save(other,"trans_part","--change_unit","cm")
reject(other,rot)
save(other,"angle_deg","--all_pairs")
subprocess.run([sys.executable,script,trans,other],check=True)
for key in ["ref_name","est_name","timestamps","seconds_from_start","distances","distances_from_start","error_array","missing"]:
    z=file_interface.load_res_file(rot)
    if key in z.info: z.info[key]+=".different"
    elif key=="missing": del z.np_arrays["timestamps"]
    elif key=="error_array": z.np_arrays[key]=z.np_arrays[key][:-1]
    else: z.np_arrays[key][0]+=1.
    Path(other).unlink(missing_ok=True)
    file_interface.save_res_file(other,z)
    reject(trans,other)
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
    total=sum(evaluate(d,name) for d in dirs)
    print("TOTAL",name,total)
    assert total=={"ORB":3829,"RTAB":3925}[name]
