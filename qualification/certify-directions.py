"""For each historical miss allow every signed distance change in a
conservative enclosure. Use Decimal and round the two sides outwards.
"""
import json
from pathlib import Path
from decimal import Decimal as D,ROUND_CEILING,ROUND_FLOOR
def read(f):
    return json.loads(Path(f).read_text(),parse_float=D)
def floor(v):return int((v*1000000).to_integral_value(rounding=ROUND_FLOOR))
def ceil(v):return int((v*1000000).to_integral_value(rounding=ROUND_CEILING))
out=['''import Std
-- If either channel's largest possible deviation cannot cross its rejection
-- threshold, no pair of admissible lever directions can trigger the alarm.
theorem noDirection (w l ew el : Int) (h : w ≤ ew ∨ l ≤ el) :
    ∀ x y : Int, x ≤ w → y ≤ l → ¬ (ew < x ∧ el < y) := by
  intros
  omega
''']
n=0
for name,rows in read('offset.json').items():
    g={i:x for i,j,x,*_ in read(name+'-score.json')}
    for i,j,d,cases in rows:
        if i not in g or abs(g[i]-d)<=50:continue
        w,l,a,b=cases['old'][:4]
        # 233 and 97 mm exceed the two measured horizontal radii.
        # a-20 and b-20 are 1000 sin(min(pi,angle+2deg)/2).
        A=ceil(abs(w-d)+D('0.466')*(a-20))
        B=ceil(abs(l-d)+D('0.194')*(b-20))
        U=floor(50+a); V=floor(50+b)
        out.append(f'theorem {name}_{i} : ∀ x y : Int, x ≤ {A} → y ≤ {B} → ¬ ({U} < x ∧ {V} < y) := noDirection {A} {B} {U} {V} (by decide)')
        n+=1
assert n==212
Path('Directions.lean').write_text('\n'.join(out)+'\n#print axioms noDirection\n')
