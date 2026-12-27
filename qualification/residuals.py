import json,math
from pathlib import Path
scores={k:{(i,j):g for i,j,g,*_ in json.loads(Path(k+'-score.json').read_text())} for k in ['orb','rtab']}
bad={}; miss={}
for key,rows in json.loads(Path('decisions.json').read_text()).items():
    bad[key]=set()
    for i,j,raw,d,w,l,ew,el,a,*_ in rows:
        if (i,j) not in scores[key]:continue
        gt=scores[key][i,j]
        if abs(gt-raw)>50:bad[key].add(i)
        if key=='orb' and w is not None and l is not None and abs(w-l)<=50 and abs(gt-(w+l)/2)>50:
            miss[i]=(gt,w,l,ew,el,raw)
print('OVERLAP',len(bad['orb']&bad['rtab']),len(miss),len(set(miss)&bad['orb']&bad['rtab']))
for i,v in sorted(miss.items(),key=lambda p:-abs(p[1][0]-(p[1][1]+p[1][2])/2))[:3]:print('MISS',i,*[round(x,2) for x in v])
for key,rows in json.loads(Path('stress.json').read_text()).items():
    for i,j,raw,d,a,m,c,s in rows:
        g=scores[key].get((i,j))
        if g is not None and m is not None and abs(m-g)>50 and a and s in ('?','in') and abs(d-g)>50:
            print('UNRESOLVED',key,i,j,round(m,2),round(g,2),round(abs(m-g),2),c)
