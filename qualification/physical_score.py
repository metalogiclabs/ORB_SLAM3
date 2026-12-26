import numpy as np,json
from collections import defaultdict,Counter
from pathlib import Path
from inputs import match
frames=[l.split() for l in open('raw/frames')]
truth=[l.split() for l in open('truth.txt') if l.strip() and not l.startswith('#')]
g={i:np.array(truth[j][1:4],float) for i,j in match(frames,truth).items()}
gt={i:1000*np.linalg.norm(g[i+10]-x) for i,x in g.items() if i+10 in g}
plans=json.load(open('estimates.json'))
stats=defaultdict(lambda:defaultdict(Counter))
loss=defaultdict(list)
for i,vals in plans.items():
    if int(i) in gt:
        for name,uv in vals.items():loss[name].append(abs(np.mean(uv)-gt[int(i)]))
old={(f,i):(x,d) for f,i,x,u,v,d in json.load(open('past/decisions.json'))}
rows=json.load(open('pred.json'))
for f,i,x,v in rows:
    prev,d=old.pop((f,i))
    assert abs(x-prev)<.00001
    if i not in gt:continue
    bad=abs(x-gt[i])>50
    key='rtab' if f=='rtab.xyz' else 'orb'
    for k in ['chain','flanks','shift','inertial','joint_shift','joint_flanks','joint_inertial','old','guard']:
        state=v.get(k,'unknown')
        if k=='old':state=d
        if k=='guard':state=d if d==v.get('inertial') else 'unknown'
        stats[key][k][state+('_bad' if bad else '_good')]+=1
assert not old
report={k:[len(a),float(np.median(a)),float(np.mean(a)),int(sum(x>20 for x in a))] for k,a in loss.items()}
print('DISTANCE',json.dumps(report))
for k,o in stats.items():print('COUNTS',k,json.dumps(o))
if '38' in plans:print('Example 38',plans['38'],gt.get(38))
Path('audit.json').write_text(json.dumps([stats,report]))
