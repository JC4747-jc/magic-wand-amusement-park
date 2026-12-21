"""Aggregate development subsets only. Never include added training samples."""
from positive_fit import report,canonical,save
from pathlib import Path
import json
e=json.loads((report/"evidence.json").read_bytes())
parts=["original","positive-dev-eval","negative-dev-eval"]
images=[k for part in parts for k in e["new"]["sets"][part]["frames"]]
assert len(images)==len(set(images))==24
result={}
for model,sets in e["summary"].items():
    for level in ("router","half"):
        a={m:sum(sets[s][level][c][m] for s in parts for c in ("Spider","Cockroach")) for m in ("tp","fp","fn")}
        assert a["tp"]+a["fn"]==20
        result.setdefault(model,{})[level]=a
print(result)
save(report/"development.json",canonical(dict(sets=parts,images=images,counts=result,independent=False)))

