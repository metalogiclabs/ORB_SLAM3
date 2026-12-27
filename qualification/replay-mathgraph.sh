#!/bin/bash
# Run with an installed MathGraph in a new scratch directory.
set -eu
test ! -e work && test ! -e state && test ! -e witness || exit 2
mkdir -p work/.mathgraph
cd work
git init -q
cat >.mathgraph/claim-dependencies.json <<'EOF'
{"version":1,"claims":{"rescue":"Repair the ten missed distance errors","preserve":"Keep fifteen admissible distances within tolerance","bounds":"Do not certify over-wide uncertainty"},"routes":[{"conclusion":"rescue","inputs":["candidate.py","cases.json"]},{"conclusion":"preserve","inputs":["candidate.py","cases.json"]},{"conclusion":"bounds","inputs":["candidate.py","cases.json"]}]}
EOF
cat >cases.json <<'EOF'
[["step-360-a",569,579,416.7302,440.4938,415.8863,433.046,95.4543],["step-360-a",570,580,398.9909,451.3806,437.3164,443.3771,106.9611],["step-360-a",571,581,435.2789,454.382,433.9167,441.6311,112.9768],["step-360-a",572,582,427.9537,454.9182,432.6085,434.966,127.7256],["step-360-b",562,572,291.0388,310.0961,283.1658,310.6619,55.4586],["step-360-b",563,573,324.2419,324.9909,295.9884,317.5244,55.0434],["step-360-b",564,574,368.9031,343.5541,337.4306,337.5271,43.1197],["step-360-b",565,575,370.5748,414.665,383.7614,403.2741,61.8074],["step-360-b",566,576,361.8366,394.3164,380.0514,395.5277,63.8887],["step-360-b",567,577,364.4442,403.1446,376.195,401.8958,72.5377],["step-360-b",568,578,306.1441,362.7132,341.7673,355.2692,75.6619],["step-360-b",569,579,389.6925,440.4938,415.8863,433.046,95.4543],["step-360-b",570,580,377.23,451.3806,437.3164,443.3771,106.9611],["step-360-b",571,581,395.7987,454.382,433.9167,441.6311,112.9768],["step-slam-a",1837,1847,231.6028,290.95,275.9162,293.864,120.8885],["step-slam-a",1838,1848,241.9001,257.6264,254.3082,262.2326,140.5356],["step-slam-b",1777,1787,296.8444,373.6985,386.7649,373.6758,255.9669],["step-slam-b",1778,1788,265.8003,356.6788,349.975,356.4021,255.8654],["step-slam-b",1779,1789,317.1153,425.6534,435.5209,420.6091,303.454],["step-slam-b",1780,1790,800.5868,485.145,477.8283,478.5716,346.184],["step-slam-b",1781,1791,486.6283,510.7116,504.4023,506.5846,369.3124],["step-slam-b",1783,1793,404.4048,485.8336,492.718,474.5062,350.7207],["step-slam-b",1784,1794,405.4809,484.3648,495.5002,473.9181,353.4719],["step-slam-b",1785,1795,376.3754,494.5262,480.0145,483.7268,357.1396],["step-slam-b",1786,1796,349.2662,451.7469,445.3602,443.2543,335.4148]]
EOF
cat >../witness <<'PY'
#!/usr/bin/env python3
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from candidate import estimate
rows=json.loads(Path('cases.json').read_text())
cid=sys.argv[1]
if cid=='bounds':
    errors=[i for _,i,j,d,w,l,g,r in rows if estimate(d,w,l,r)[1] and r>50]
else:
    bad=cid=='rescue'
    errors=[i for _,i,j,d,w,l,g,r in rows if (abs(d-g)>50)==bad and abs(estimate(d,w,l,r)[0]-g)>50]
print(json.dumps({'observed':errors,'expected':[]}))
sys.exit(int(bool(errors)))
PY
chmod +x ../witness
rootdir=$(dirname "$PWD")
export PYTHONDONTWRITEBYTECODE=1
echo 'def estimate(d,w,l,r): return (w+l)/2, r<=50' >candidate.py
git add .
git -c user.name='Local replay' -c user.email='local@example.invalid' commit -qm 'Replay distances'
mg(){ python -m mathgraph_check.codex_hook "$1" --state "$rootdir/state" "${@:2}"; }
mg adopt --root "$PWD" --checker "$rootdir/witness" >../base
mg check >../pass
echo 'def estimate(d,w,l,r): return d, True' >candidate.py
mg check >../negative || true
git restore candidate.py
mg check >../restored
python - <<'PY'
import json
for name in ['pass','negative','restored']:
    d=json.load(open('../'+name))['results']
    failed={k for k,v in d.items() if v['status']=='FAIL'}
    assert failed==({'rescue','bounds'} if name=='negative' else set())
    print(name,d)
PY
