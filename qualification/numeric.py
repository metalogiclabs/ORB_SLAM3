from pathlib import Path
import json,math
for src in ['decisions','stress']:
    ref=json.loads(Path('locked/'+src+'.json').read_text())
    for f in Path('.').glob(src+'-*.json'):
        candidate=json.loads(f.read_text())
        worst=0
        count=0
        assert ref.keys()==candidate.keys()
        for engine,a in ref.items():
            b=candidate[engine]
            assert len(a)==len(b)
            for u,v in zip(a,b):
                assert len(u)==len(v)
                for x,y in zip(u,v):
                    if x==y: continue
                    assert isinstance(x,float) and isinstance(y,float),(x,y)
                    count+=1
                    worst=max(worst,abs(x-y))
                    assert abs(x-y)<.001
        print('COMPARE',f,count,worst)
