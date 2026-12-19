"""Derive bounded local worker using the archived bug replay policy."""
from prepare_bug_floor import derive,Path
from runpy import run_path
run_path('Tools/prepare_bug_floor.py',run_name='__main__')
s=Path('Tools/local_bug_floor.py').read_text()
def span(a,b):
    return s[s.index(a):s.index(b,s.index(a))]
derive('local_bug_floor.py','local_confusers.py','3699eb2bd85a7f7ff21507060f8f4ae5f5253a47d38470e3ff2148766079af8a',[
    ('six-win-compare-bugfloor-','six-win-compare-confusers-'),
    (span('        evidence=','        dev=run'),"""        evidence=ROOT/'Reports/bug-confusers-20261219/binding.json'
        scope=evidence.with_name('labels.zip')
        assert digest(evidence)=='6d7ad7711603db43d6dfbdeeb68e710a652ebaae7ea660ac9401da0ca890b093'
        assert digest(scope)=='fbadeced1cec1472eaaf1cae36b792ce05199a99922c19bcb63f60ea79327d31'
        records=json.loads(evidence.read_bytes())['records']
        assert len(records)==len({r['group'] for r in records})==17
        from dataclasses import replace
"""),
    (span('        def frames():','        def triples'),"""        low=replace(cfg,conf=.05)
        probe=server.SceneRouter(None,run/'inactive.pt',dev,server.run_yolo_predict,server.detections_from_result,low,low.device)
        report['probe']=vars(low)
        def frames():
            with zipfile.ZipFile(scope) as z:
                for r in records:
                    if r['role']=='hold':continue
                    key=r['key']
                    raw=(ROOT/'.codex-tmp/yolo-training/bug-confusers-20261218/frames'/(key+'.jpg')).read_bytes()
                    yield key,'unassigned',raw,z.read(key+'.txt'),dict(boxes=[b for c,b in r['gt']],
                        imageSHA256=r['frame'],labelSHA256=r['annotation'])
"""),
    (span("            if split=='valid':","            report['rows']"),"""            diagnostic,_=probe.infer(SimpleNamespace(image=im,scene='bugs',frame_id=i+1))
            assert diagnostic['status']=='OK' and diagnostic['weights_sha256']==expected
            guard.check()
"""),
    ('raw=pred,filtered=filtered','low=triples(diagnostic["detections"]),raw=pred,filtered=filtered'),
    (span("        assert Counter(r['split']", "        guard.check(force=True)"),"""        assert Counter(r['split'] for r in report['rows'])==dict(unassigned=14)
""")])
derive('local_bug_floor.ps1','local_confusers.ps1','73bbfb9d23779bd2a4948ea5a878b97aa72cd7a612daa0a4c8f11b9e0cbcb5fe',
       [('Tools/local_bug_floor.py','Tools/local_confusers.py')])

