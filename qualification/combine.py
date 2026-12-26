import json
from pathlib import Path
wheel=json.loads(Path('predictions.json').read_text())
laser=json.loads(Path('laser.json').read_text())
assert len(wheel)==len(laser)
out=[]
for w,l in zip(wheel,laser):
    assert w[:6]==l[:6]
    # If either source can fail arbitrarily, every acceptable world
    # must be excluded by both. Do not require consistent error signs.
    v=[a if a==b else '?' for a,b in zip(w[9:],l[9:])]
    out.append(w[:6]+[w[6:9],l[6:9]]+v)
Path('both.json').write_text(json.dumps(out,allow_nan=False))
