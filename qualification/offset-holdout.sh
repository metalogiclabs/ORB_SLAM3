#!/bin/bash
# Supply the directory with offset.json and both *-score.json files.
# Requires the MathGraph CLI package. Keep the output outside its checkout.
set -eu
base=$(mktemp -d)
mkdir -p "$base/work/.mathgraph"
cp "$1"/{offset,orb-score,rtab-score}.json "$base/work"
cd "$base/work"
git init -q
export PYTHONDONTWRITEBYTECODE=1
python - <<'PY'
from pathlib import Path
import json
claims={'distance':'Reduce historical midpoint failures without adding any',
        'inside':'Never mark a historical bad report inside',
        'alarm':'Never reject a historical good report'}
routes=[dict(conclusion=c,inputs=['arm','offset.json','orb-score.json','rtab-score.json']) for c in claims]
Path('.mathgraph/claim-dependencies.json').write_text(json.dumps(dict(version=1,claims=claims,routes=routes)))
PY
cat >../judge <<'PY'
#!/usr/bin/env python3
from pathlib import Path
import json,sys
def load(n):return json.loads(Path(n+'.json').read_text())
key=Path('arm').read_text().strip()
claim=sys.argv[1]
mistakes=set(); better=set()
for name,rows in load('offset').items():
    ref={(i,j):g for i,j,g,*_ in load(name+'-score')}
    for i,j,d,a in rows:
        if (i,j) not in ref:continue
        g=ref[i,j]
        k='full' if key=='geometry' else key
        w,l=a[k][:2]
        ew,el=a['old' if key=='geometry' else key][2:4]
        old=abs(sum(a['old'][:2])/2-g)>50
        new=abs((w+l)/2-g)>50
        if old and not new:better.add(i)
        inside=max(abs(w-d)+ew,abs(l-d)+el)<=50
        alarm=min(abs(w-d)-ew,abs(l-d)-el)>50
        bad=abs(d-g)>50
        if claim=='distance' and new and not old:mistakes.add(i)
        if claim=='inside' and inside and bad:mistakes.add((name,i))
        if claim=='alarm' and alarm and not bad:mistakes.add((name,i))
n=len(mistakes)+int(claim=='distance' and not better)
print(json.dumps({'observed':n,'expected':0}))
sys.exit(int(n>0))
PY
chmod +x ../judge
echo geometry >arm
git add .
git -c user.name='Local replay' -c user.email='local@example.invalid' commit -qm 'Camera point replay'
mg(){ python -m mathgraph_check.codex_hook "$1" --state "$base/state" "${@:2}"; }
mg adopt --root "$PWD" --checker "$base/judge" >../adoption
for panel in office1-3 office1-4 cafe1-2; do
    cp "$1/$panel"/{offset,orb-score,rtab-score}.json .
    for mode in geometry full old; do
        echo "$mode" >arm
        mg check >../receipt || test -s ../receipt
        python -c 'import json,sys; print(sys.argv[1],open("arm").read().strip(),json.dumps(json.load(open("../receipt"))["results"],sort_keys=True))' "$panel"
    done
done
