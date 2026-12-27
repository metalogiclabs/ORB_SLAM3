import sys,json,random,secrets,itertools,collections,os
from pathlib import Path
D=[(1,0),(0,1),(-1,0),(0,-1)]
def move(p,d):return tuple(a+b for a,b in zip(p,d))
def solve(worlds):
    start=((0,0),tuple(itertools.combinations(range(len(worlds)),2)))
    q=collections.deque([(start,[start[0]])])
    seen={start}
    while q:
        (p,pairs),path=q.popleft()
        if not pairs:return path,len(seen)
        for d in D:
            r=move(p,d)
            if any(r not in w for w in worlds):continue
            rem=tuple((a,b) for a,b in pairs if worlds[a][r]==worlds[b][r])
            key=r,rem
            if key not in seen:
                seen.add(key)
                q.append((key,path+[r]))
    return None,len(seen)

def generate():
    import numpy as np,cv2
    rng=random.Random(secrets.randbits(64))
    out=[];truth=[]
    for n in range(6):
        cells=list(itertools.product(range(-5,6),repeat=2))
        worlds=[]
        for i in range(4):
            w={p:int(rng.random()<.17) if sum(map(abs,p))>=3 else 0 for p in cells if rng.random()>.04 or p==(0,0)}
            worlds.append(w)
        if n==5:worlds[3]=worlds[2].copy()
        path,count=solve(worlds)
        print('PLAN',n,path,count)
        Path('model%d.json'%n).write_text(json.dumps([[[[x,y,v] for (x,y),v in w.items()] for w in worlds],path]))
        if path is None:continue
        k=rng.randrange(4)
        truth.append([n,k])
        root=Path('case'+str(n))/'rgbd_dataset_freiburg1_active'
        for a in ['rgb_sync','depth_sync']:(root/a).mkdir(parents=True)
        tex=cv2.resize(np.random.default_rng(rng.randrange(2**32)).integers(0,256,(200,240),dtype=np.uint8),(960,800))
        for (x,y),v in worlds[k].items():
            cv2.rectangle(tex,(477+10*x,397+10*y),(483+10*x,403+10*y),255*v,-1)
        frames=[(0,0)]*6
        stops=[5]
        for p,r in zip(path,path[1:]):
            frames.extend([tuple((a+b)/2 for a,b in zip(p,r)),r,r])
            stops.append(len(frames)-1)
        with open('case%d/list'%n,'w') as f:
            for j,(x,y) in enumerate(frames):
                t='%.6f'%(1300000000+j/30)
                u,v=160+int(x*10),160+int(y*10)
                a=root/'rgb_sync'/(t+'.png');b=root/'depth_sync'/(t+'.png')
                cv2.imwrite(str(a),cv2.cvtColor(tex[v:v+480,u:u+640],cv2.COLOR_GRAY2BGR))
                cv2.imwrite(str(b),np.full((480,640),10500,np.uint16))
                print(t,a,b,file=f)
        out.append([n,path,stops,[[w[p] for p in path] for w in worlds]])
    Path('public.json').write_text(json.dumps(out))
    Path('answers').write_text(json.dumps(truth))

def predict(engine):
    import cv2,numpy as np
    result=[]
    for n,path,stops,codes in json.load(open('public.json')):
        lines=Path('case%d/list'%n).read_text().splitlines()
        a=np.loadtxt('case%d/poses'%n,ndmin=2)
        if engine=='orb':a=np.delete(a[a[:,1]==2],1,axis=1)
        pts=[];bits=[];worst=0
        for i,j in enumerate(stops):
            t,f,_=lines[j].split()
            rows=a[abs(a[:,0]-float(t))<.002]
            # Only within a commanded stationary dwell, never across an edge.
            for earlier in range(j-1,(-1 if i==0 else j-2),-1):
                if len(rows):break
                u,g,d=lines[earlier].split()
                if Path(f).read_bytes()!=Path(g).read_bytes() or Path(lines[j].split()[2]).read_bytes()!=Path(d).read_bytes():break
                rows=a[abs(a[:,0]-float(u))<.002]
            if not len(rows):break
            pts.append(rows[0,1:4])
            for h in range(i):
                err=abs(np.linalg.norm(pts[h]-pts[i])*1000-40*np.linalg.norm(np.subtract(path[h],path[i])))
                worst=max(worst,err)
            bits.append(int(cv2.imread(f)[240,320,0]>127))
        votes=[i for i,c in enumerate(codes) if c==bits]
        result.append([n,votes[0] if len(votes)==1 and worst<20 else None,len(pts),float(worst)])
    print('RESULT',engine,result)
    Path('votes').write_text(json.dumps(result))
if __name__=='__main__':
    if sys.argv[1]=='gen':generate()
    else:predict(sys.argv[1])
