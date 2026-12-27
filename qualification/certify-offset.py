"""Extract conservative integer premises in units of 0.000001 mm."""
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
import json
from pathlib import Path
def read(path):
    return json.loads(Path(path).read_text(),parse_float=D)
def lo(x):
    return int((x*1000000).to_integral_value(rounding=ROUND_FLOOR))
def hi(x):
    return int((x*1000000).to_integral_value(rounding=ROUND_CEILING))
out=['import Std','set_option maxRecDepth 8192','set_option maxHeartbeats 4000000',
'''-- Every listed error is over tolerance and even its upper enclosure
-- is below the ideal rejection threshold with the original budgets.
def blocked (errLo errHi wLo lLo : Int) : Prop :=
  50000000 < errLo ∧ errLo ≤ errHi ∧ errHi ≤ 50000000 + max wLo lLo
instance (a b c d : Int) : Decidable (blocked a b c d) := by unfold blocked; infer_instance
-- A false inside with both sources outside their budgets.
def breach (errLo wIn lIn wOver lOver : Int) : Prop :=
  50000000 < errLo ∧ wIn ≤ 50000000 ∧ lIn ≤ 50000000 ∧ 0 < wOver ∧ 0 < lOver
instance (a b c d e : Int) : Decidable (breach a b c d e) := by unfold breach; infer_instance
''']
counts=[0,0]
for name,rows in read('offset.json').items():
    ref={i:g for i,j,g,*_ in read(name+'-score.json')}
    for i,j,d,a in rows:
        if i not in ref:continue
        gt=ref[i];e=abs(d-gt)
        if e<=50:continue
        u,v=a['old'][2:4]
        out.append(f'theorem {name}_{i}_blocked : blocked {lo(e)} {hi(e)} {lo(u)} {lo(v)} := by decide')
        counts[0]+=1
        w,l,r,s,*_=a['full']
        if a['full'][-1]=='in':
            out.append(f'theorem {name}_{i}_breach : breach {lo(e)} {hi(abs(w-d)+r)} {hi(abs(l-d)+s)} {lo(abs(gt-w)-r)} {lo(abs(gt-l)-s)} := by decide')
            counts[1]+=1
assert counts==[212,52]
print('COUNT',counts)
Path('Misses.lean').write_text('\n'.join(out)+'\n')
