"""Run only after decisions are saved. Independent TUM reference timestamps."""
from inputs import match
from collections import Counter,defaultdict
from pathlib import Path
import json,sys,numpy as np
frames=[l.split() for l in open('frames')]
truth=[l.split() for l in open('truth.txt') if l.strip() and not l.startswith('#')]
assoc=match(frames,truth)
g={i:np.array(truth[j][1:4],float) for i,j in assoc.items()}
out=defaultdict(Counter)
for path,i,x,u,v,decision in json.load(open('decisions.json')):
    name='rtab' if path=='rtab.xyz' else ('base' if '-base.' in path else 'fix')
    c=out[name]
    c['claims']+=1
    if i not in g or i+10 not in g:
        c['missing']+=1
        continue
    t=float(1000*np.linalg.norm(g[i+10]-g[i]))
    err=abs(x-t)
    c['scored']+=1
    c[decision+('_bad' if err>50 else '_good')]+=1
    if min(u,v)>=0 and abs(u-v)<=20:
        c['gate']+=1
        if max(abs(u-t),abs(v-t))>20:c['either_outside_budget']+=1
        if min(abs(u-t),abs(v-t))>20:c['both_outside_budget']+=1
    if i==38:c['at38_'+decision+('_bad' if err>50 else '_good')]+=1
    if decision=='alarm' and err<=50 and c['alarm_good']==1:
        print('False alarm',path,i,'claim forward reverse reference',x,u,v,t)
    if decision=='inside' and err>50 and c['inside_bad']==1:
        print('False clearance',path,i,'claim forward reverse reference',x,u,v,t)
for name,c in out.items():
    print(name,json.dumps(c,sort_keys=True))
Path('score.json').write_text(json.dumps(out,indent=2))
