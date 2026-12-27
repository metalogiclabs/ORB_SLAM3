"""Independent replay from source maps, PNGs, trajectories and sealed answers."""
from pathlib import Path
from PIL import Image
from math import dist
import json,sys
def read(f):return json.loads(Path(f).read_text())
for engine in ('rtab','orb'):
    cases=read(engine+'/votes')
    guesses={}
    for n,vote,_,_ in cases:
        raw,path=read(f'scenes/model{n}.json')
        maps=[{(x,y):v for x,y,v in w} for w in raw]
        records=[]
        for l in Path(f'{engine}/case{n}/poses').read_text().splitlines():
            if not l.strip() or l.startswith('#'):continue
            a=list(map(float,l.split()))
            if engine=='orb':
                if a.pop(1)!=2:continue
            records.append(a[:4])
        lines=Path(f'scenes/case{n}/list').read_text().splitlines()
        options=set(range(len(maps)))
        locations=[]
        for k,point in enumerate(path):
            stop=5+3*k
            frames=range(stop,stop-(2 if k else 6),-1) if sys.argv[1]=='dwell' else [stop]
            found=None
            for j in frames:
                parts=lines[j].split()
                assert all((Path('scenes')/a).read_bytes()==(Path('scenes')/b).read_bytes() for a,b in zip(parts[1:],lines[stop].split()[1:]))
                hits=[r[1:] for r in records if abs(r[0]-float(parts[0]))<.002]
                if hits:
                    assert len(hits)==1
                    found=hits[0]
                    break
            if found is None:break
            if any(abs(dist(found,r)*1000-dist(point,path[i])*40)>=20 for i,r in enumerate(locations)):break
            locations.append(found)
            value=Image.open(Path('scenes')/parts[1]).getpixel((320,240))[0]
            options={i for i in options if maps[i][tuple(point)]==int(value>=128)}
        prediction=options.pop() if len(locations)==len(path) and len(options)==1 else None
        assert prediction==vote
        guesses[n]=prediction
    labels=dict(read('labels/answers'))
    assert labels.keys()==guesses.keys()
    print('RESULT',engine,[(i,t,guesses[i]) for i,t in labels.items()])
    assert all(v is None or v==labels[i] for i,v in guesses.items())
