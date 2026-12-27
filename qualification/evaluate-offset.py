"""Only after sealing. Count engine windows separately from unique intervals."""
from collections import Counter
from pathlib import Path
import json, math
rows=json.loads(Path('offset.json').read_text())
summary={}; unique={}; bads={}; alarms={}
for name,table in rows.items():
    refs={(i,j):(g,d) for i,j,g,d,*_ in json.loads(Path(name+'-score.json').read_text())}
    C=Counter();bads[name]=set();alarms[name]=set()
    C['all']=len(refs); C['allBad']=sum(abs(g-d)>50 for g,d in refs.values())
    for i,j,d,arms in table:
        if (i,j) not in refs:continue
        gt,original=refs[i,j]
        assert abs(original-d)<1e-4
        if (i,j) in unique:assert unique[i,j]==(gt,{k:v[:4] for k,v in arms.items()})
        unique[i,j]=(gt,{k:v[:4] for k,v in arms.items()})
        C['paired']+=1
        bad=abs(gt-d)>50
        if bad:bads[name].add(i)
        C['bad']+=bad
        C['more100']+=abs(gt-d)>100
        C['more150']+=abs(gt-d)>150
        C['unbudgeted']+=bad and all(abs(d-x)>50 for x in arms['full'][:2])
        C['oldMidBadOnErrors']+=bad and abs(sum(arms['old'][:2])/2-gt)>50
        C['fullMidBadOnErrors']+=bad and abs(sum(arms['full'][:2])/2-gt)>50
        for key,(w,l,a,b,alarm,proposal,cert,radius,state) in arms.items():
            C[key+'Hit']+=alarm and bad
            C[key+'FP']+=alarm and not bad
            C[key+'FI']+=state=='in' and bad
            C[key+'Oracle']+=abs(d-gt)>50+max(a,b)
            C[key+'Unknown']+=state=='?'
            if key=='full':
                C['bothBudgetsFail']+=abs(gt-w)>a and abs(gt-l)>b
                if alarm:alarms[name].add(i)
                if proposal is not None:
                    C['proposed']+=1;C['proposalWrong']+=abs(proposal-gt)>50
                if cert is not None:
                    C['bounded']+=1;C['boundWrong']+=abs(cert-gt)>50
                C['wrongClear']+=not bad and alarm and proposal is not None and abs(proposal-gt)>50
                C['bothNear']+=bad and abs(gt-w)<=a and abs(gt-l)<=b
                C['bothWithin50']+=bad and abs(gt-w)<=50 and abs(gt-l)<=50
    summary[name]=dict(C)
    print('ENGINE',name,json.dumps(dict(C)))
P=Counter()
for (i,j),(g,arms) in unique.items():
    P['pairs']+=1
    for k in ['old','full','reversed']:
        w,l,a,b=arms[k];m=(w+l)/2
        for tag,x in [('W',w),('L',l),('M',m)]:
            P[k+tag+'bad']+=abs(x-g)>50
            P[k+tag+'sum']+=abs(x-g)
        P[k+'budgetW']+=abs(w-g)>a;P[k+'budgetL']+=abs(l-g)>b
        P[k+'bothFail']+=abs(w-g)>a and abs(l-g)>b
    u,v=[abs(sum(arms[k][:2])/2-g) for k in ['old','full']]
    P['rescued']+=u>50 and v<=50;P['new']+=u<=50 and v>50
    P['closer']+=v<u
    if i in bads['orb'] & bads['rtab']:
        P['shared']+=1;P['sharedOldBad']+=u>50;P['sharedNewBad']+=v>50
    if i in [880,910,930,1413]:
        print('EXAMPLE',i,round(g,3),*[list(map(lambda z:round(z,3),arms[k][:2])) for k in ['old','full','reversed']])
print('PHYSICAL',json.dumps(dict(P)))
summary['physical']=dict(P)
Path('summary.json').write_text(json.dumps(summary,indent=2))
