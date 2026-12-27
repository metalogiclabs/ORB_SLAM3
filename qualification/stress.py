"""Secondary scalar positive control. No tracker rerun, no changes to nominal scores."""
from pathlib import Path
from repair import repair
import json,sys
if sys.argv[1]=='predict':
    out={}
    for engine,rows in json.loads(Path('decisions.json').read_text()).items():
        arms=[]
        for i,j,a,d,w,l,ew,el,*_ in rows:
            if i%10 or d is None: continue
            # Gross report offset, then residual overestimate after partial correction.
            bad=a+4000
            residual=d+100
            alarm,mid,cert,radius,status=repair(bad,residual,w,l,ew,el)
            arms.append([i,j,bad,residual,alarm,mid,cert,status])
        out[engine]=arms
    Path('stress.json').write_text(json.dumps(out,allow_nan=False))
else:
    from collections import Counter
    for engine,rows in json.loads(Path('stress.json').read_text()).items():
        g={(r[0],r[1]):r[2] for r in json.loads(Path(engine+'-score.json').read_text())}
        c=Counter()
        for i,j,bad,d,alarm,m,cert,status in rows:
            c['tested']+=1
            if (i,j) not in g:continue
            gt=g[i,j];c['scored']+=1
            c['alarm']+=alarm
            if alarm and status in ('in','?') and abs(d-gt)>50:
                c['target']+=1
                if m is not None:
                    c['attempt']+=1
                    c['resolved']+=abs(m-gt)<=50
                if cert is not None:
                    c['cert']+=1
                    c['certBad']+=abs(cert-gt)>50
            if m is not None:
                c['proposed']+=1
                c['bad']+=abs(m-gt)>50
        print('STRESS',engine,json.dumps(dict(c)))
