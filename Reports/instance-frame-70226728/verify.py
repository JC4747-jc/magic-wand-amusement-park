"""Check archived traces, or collect both local Unity runs with --collect."""
from pathlib import Path
import sys, hashlib, json, datetime, subprocess

base = Path(__file__).resolve().parent
root = base.parents[1]
asset = 'Assets/Scripts/Perception/ParkStereoReceiver.cs'
parent = 'eb04f204a4a0553c08c34e2086b7f3df698d5425'
def digest(data):
    return hashlib.sha256(data).hexdigest()
def sha(path):
    return digest(path.read_bytes())
def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
def check(rows, fixed):
    expected = []
    for profile in 'tree bugs statue room plant pet'.split():
        dup = 'absent pending pending 4 4 4 7' if fixed or profile == 'tree' else '1 2 3 4 5 6 7'
        for n, (a, b) in enumerate(zip(dup.split(), 'pending pending 3 4 5 6 7'.split()), 1):
            expected.append(f'{profile}\t{n}\t{a}\t{b}')
    if rows != expected:
        raise ValueError((len(rows), [(a,b) for a,b in zip(rows,expected) if a!=b][:5]))

if sys.flags.optimize:
    raise RuntimeError('Enable assertions')
report = base / 'evidence.json'
if '--collect' in sys.argv:
    project = Path('D:/MagicMRSourceCandidate/20261120')
    android = base.parent / 'android-bronze-20261222'
    manifest = android / 'candidate-input.json'
    assert sha(manifest) == '717a3e47b4f7ce90bf9d91beb3b50b65c06af4282a33741617616d4e37ea2d10'
    def payload(path):
        items = read(path)['payloadFiles']
        files = {x['path']:x['sha256'] for x in items}
        assert len(files)==len(items)
        return files
    files = payload(manifest)
    assert len(files)==1860 and files[asset]==digest(subprocess.check_output(['git','show',parent+':'+asset],cwd=root))
    candidate = sha(base/'Receiver.cs.txt')
    info = dict(parent=parent, prior=files[asset], candidate=candidate, manifest=sha(manifest),
                verified=datetime.datetime.now().astimezone().isoformat(), runs={})
    for suffix, ext in [('cs',''),('meta','.meta')]:
        files['Assets/Editor/ParkBridgeRouteChecks.cs'+ext] = sha(base/f'routes.{suffix}.txt')
    for v, name in enumerate(['before.tsv','after.tsv'],1):
        run = base.name+'-BridgeRoutes-v'+str(v)
        output = project/'.codex-tmp'/('park-bridge-route-checks-'+run)
        src = base/run/'source-input.json'
        stats = base.parent/'park-bridge-routes-20261122'/run/'resources.json'
        r = read(stats)
        if v==2:
            files[asset]=candidate
        assert payload(src)==files and sha(src)==r['sourceMetadataSha256']
        assert r['passed'] and not r['guardStop'] and r['exitCode']==0 and not r['changedAssets']
        assert (output/'result.txt').read_text(encoding='utf-8-sig').strip()=='PASS: recorded six synthetic identity traces.'
        raw=(output/'identity.tsv').read_text(encoding='utf-8-sig')
        check(raw.splitlines(),v==2)
        (base/name).write_bytes(raw.encode())
        info['runs'][name]=dict(source=sha(src),resources=sha(stats),trace=sha(base/name),
            minSampleFreeGiB=min(x['freeRAMGiB'] for x in r['samples']))
    restored = {p.relative_to(project).as_posix():sha(p) for d in ['Assets','Packages','ProjectSettings']
                for p in (project/d).rglob('*') if p.is_file()}
    assert restored==read(android/'before.json')
    info['restored']=len(restored)
    info['scripts']={s:sha(base/s) for s in ['verify.py','run.ps1','bounded.ps1','routes.cs.txt','routes.meta.txt']}
    report.write_bytes(json.dumps(info,indent=2).encode())
data=read(report)
assert data['parent']==parent
for name,item in data['runs'].items():
    assert sha(base/name)==item['trace']
    check((base/name).read_text().splitlines(),name=='after.tsv')
assert set(data['runs'])=={'before.tsv','after.tsv'}
assert all(sha(base/name)==value for name,value in data['scripts'].items())
assert any(p.is_file() and sha(p)==data['candidate'] for p in [base/'Receiver.cs.txt',root/asset])
print('Verified 84 synthetic rows, fixture restored:',data['restored'])
