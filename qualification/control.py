"""Post-score diagnosis only. Compare with an always-inside baseline.
Report common-mode misses and a synthetic factor-of-two scale experiment.
"""
import json,numpy as np
from inputs import match
from decide import verdict
from collections import Counter,defaultdict
a=[s.split() for s in open('frames')]
b=[s.split() for s in open('truth.txt') if s.strip() and not s.startswith('#')]
g={i:np.array(b[j][1:4],float) for i,j in match(a,b).items()}
stats=defaultdict(Counter)
seen=set()
for f,i,x,u,v,d in json.load(open('decisions.json')):
    if i not in g or i+10 not in g:continue
    t=float(np.linalg.norm(g[i+10]-g[i])*1000)
    n='rtab' if f=='rtab.xyz' else 'base' if '-base.' in f else 'fix'
    s=stats[n]
    if d=='inside' and abs(x-t)>50:
        assert abs(u-t)>20 and abs(v-t)>20
        s['sharedMiss']+=1
    if d=='alarm' and abs(x-t)<=50:
        assert abs(u-t)>20 and abs(v-t)>20
        s['sharedFalseAlarm']+=1
    if abs(x-t)<=50 and abs(2*x-t)>50:
        s['scaleFault']+=1
        s['claimOnly_'+verdict(2*x,u,v)]+=1
        s['commonScale_'+verdict(2*x,2*u,2*v)]+=1
    if i==38 and n not in seen:
        seen.add(n)
        print('Window 38',n,'witness',u,v,'reference',t)
for n,s in stats.items():print('Post-test',n,json.dumps(s,sort_keys=True))
