from acquire import *
from collections import Counter
from inputs import match
a=[l.split() for l in open('frames')]
b=[l.split() for l in open('reference.txt') if l.strip() and not l.startswith('#')]
g={i:np.array(b[j][1:4],float) for i,j in match(a,b).items()}
refs=np.loadtxt('motion.txt')
extra=json.load(open('estimates.json'))
rows=json.load(open('frozen.json'))
results={}
for name in ('orb','rtab'):
    report={k:Counter() for k in ['policy','endpoint','chain','inertial','full','oracle','CI_first','budget']}
    batch=[row for row in rows if row[0]==name]
    count=sum('I' in r for _,i,x,z,c,r in batch)
    # Same number of full purchases, selected independently of readings.
    import random
    blind=set(random.Random(2701).sample(range(len(batch)),count))
    stat=Counter(total=len(batch),possible=len(refs),imu=count)
    for j,(_,i,x,z,c,r) in enumerate(batch):
        e=verdict(x,*refs[i,1:])
        h,t=[verdict(x,*extra.get(str(i),{}).get(k,[-1,-1])) for k in ['chain','inertial']]
        w=e,h,t
        assert z==answer(w) and c==cost(3 if e==h else 7)
        stat['paid']+=c
        stat['oracle']+=opt[w]
        stat['CI_first']+=41 if h==t else 43
        stat['full']+=43
        if i not in g or i+10 not in g:
            stat['unscored']+=1
            continue
        y=1000*np.linalg.norm(g[i]-g[i+10])
        bad=abs(x-y)>50
        wrong='inside' if bad else 'alarm'
        stat['atLeastTwoWrong']+=int(w.count(wrong)>=2)
        stat['E_C_bothWrong']+=int(e==h==wrong)
        for k,v in zip(report,[z,e,h,t,answer(w),answer(w),answer(w),z if j in blind or e==h else 'unknown']):
            report[k][v+('_bad' if bad else '_good')]+=1
    assert report['full']==report['policy']
    results[name]=dict(stats=stat,counts=report)
    print('RESULT',name,json.dumps(results[name]))
Path('acquired.json').write_text(json.dumps(results,indent=2))
