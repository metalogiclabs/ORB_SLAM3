"""Descriptive detection guarantees under two valid symmetric error bounds."""
from pathlib import Path
from statistics import median
import json
errors=[]
for name,rows in json.loads(Path('offset.json').read_text()).items():
    ref={i:g for i,j,g,*_ in json.loads(Path(name+'-score.json').read_text())}
    e=[abs(d-ref[i]) for i,j,d,_ in rows if i in ref and abs(d-ref[i])>50]
    errors+=e
    if e:print('SEPARATION',name,len(e),min(e),median(e),max(e))
if errors:
    print('SEPARATION','both',len(errors),min(errors),median(errors),max(errors))
    for radius in (0,1,2,5,10,15,20,25):
        print('GUARANTEED',radius,sum(e>50+2*radius for e in errors))
