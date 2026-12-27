import json,sys,math,random,collections
from pathlib import Path
def read(f):return json.loads(Path(f).read_text())
if sys.argv[1]=='mask':
    groups={}
    labels={}
    for a,b in zip(read('predictions.json'),read('laser.json'),strict=True):
        assert a[:6]==b[:6]
        key=f'{a[0]}-{a[2]}'
        tag=labels.setdefault(key,random.SystemRandom().randrange(2))
        rows=groups.setdefault(key,[])
        if None in (a[6],b[6]):continue
        lo=max(0,math.floor(min(x[6]-x[8] for x in (a,b))))
        hi=math.ceil(max(x[6]+x[8] for x in (a,b)))
        rows.append([lo,hi,a[1],a[4]/(4 if tag else 1)])
    Path('secret').write_text(json.dumps(labels))
    Path('panel').write_text(json.dumps(groups))
else:
    out={}
    for k,rows in read('panel').items():
        pick=min((r for r in rows if 4*r[0]>r[1]+400),key=lambda r:(r[1],r[2]),default=None)
        if pick is None:out[k]=[None,None];continue
        l,h,t,y=pick
        vote=1 if l/4-50<=y<=h/4+50 else 0 if l-50<=y<=h+50 else None
        out[k]=[t,vote]
    Path('sealed').write_text(json.dumps(out))
