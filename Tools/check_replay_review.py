"""Check page identity and pre-existing review intake. Never write reviewer decisions."""
from review_confuser_replay import PAGE,BASE,ROOT,OUT,build,require,template,digest,save,canonical
from review_bug_confusers import intake
from pathlib import Path
import sys

if __name__=='__main__':
    require(PAGE.read_bytes()==build(),'page mismatch')
    data=template(PAGE)[1]
    require(data==template(BASE)[1] and len(data['rows'])==700,'queue')
    result=intake(data,list(map(Path,sys.argv[1:])))
    if not sys.argv[1:]:
        save(OUT/'checks.json',canonical(dict(page=digest(PAGE),base=digest(BASE),pin=data['pin'],
            annotationRowsUnchanged=700,approved=False,screenFixtures=True,
            screens={p.name:digest(p) for p in [ROOT/f'replay-{i}.png' for i in [4,10,'pair']]})))
    for k in ('bugs/longlegs','bugs/confuser'):print(k,result['counts'][k])
