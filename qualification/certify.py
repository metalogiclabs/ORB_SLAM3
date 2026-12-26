from pathlib import Path
import json, sys, math, hashlib
from decimal import Decimal, getcontext
getcontext().prec=80

# No references: generate small kernel-checkable theorems only from the sealed rows.
data=Path("both.json").read_bytes()
print("FORECAST",hashlib.sha256(data).hexdigest())
rows=json.loads(data,parse_float=Decimal)
code=Path('qualification/Wheel.lean').read_text()+'\n'+Path('qualification/Collateral.lean.in').read_text()
ns=0
names=set()
for engine,lag,i,j,d,a,w,l,td,ta in rows:
    assert j-i==lag and engine in ('orb','rtab') and lag in (10,30)
    for m,label in enumerate([td,ta]):
        if label!='out': continue
        c,t=(a,5) if m else (d,50)
        x,y=w[m],l[m]
        e,h=(2,2) if m else (w[2],l[2])
        assert None not in [x,y,e,h]
        S=10**6
        C,T,X,E,Y,H=map(int,(round(c*S),t*S,round(x*S),math.ceil(e*S),round(y*S),math.ceil(h*S)))
        tag=f'cert_{engine}_{lag}_{i}_{m}'
        assert tag not in names
        names.add(tag)
        assert min(abs(C-X)-E,abs(C-Y)-H)>T+2, tag
        code+=f"""
theorem {tag} (c x y w : Int)
    (hc : Near {C} 1 c) (hx : Near {X} 1 x) (hy : Near {Y} 1 y)
    (valid : Near x {E} w ∨ Near y {H} w) : ¬ Near c {T} w :=
  roundedAlarm {C} {T} {X} {E} {Y} {H} (by decide) c x y w hc hx hy valid
"""
        ns+=1
print('CERTIFICATES',ns,'rows',len(rows))
Path('Replay.lean').write_text(code)
