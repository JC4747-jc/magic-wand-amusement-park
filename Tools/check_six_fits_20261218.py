"""Bind the protected local fits to the published development audit."""
import json, sys, hashlib
from zipfile import ZipFile
from io import BytesIO
from PIL import Image
from pathlib import Path

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_bytes().decode('utf-8-sig'))

def size_counts():
    archive = Path('.codex-tmp/yolo-training/six-dev-20261218.zip')
    with archive.open('rb') as stream:
        assert hashlib.file_digest(stream,'sha256').hexdigest()==audit['dev_sha256']
    summary = {}
    with ZipFile(archive) as z:
        for profile,splits in audit['profiles'].items():
            names = json.loads(z.read(profile+'/data.yaml').split(b'names: ')[1])
            for split,details in splits.items():
                sizes = {n:[] for n in names}
                prefix = profile+'/'+split+'/'
                for key in z.namelist():
                    if not key.startswith(prefix+'images/'): continue
                    with Image.open(BytesIO(z.read(key))) as im:
                        w,h = im.size
                    label = prefix+'labels/'+Path(key).stem+'.txt'
                    for line in z.read(label).splitlines():
                        k,x,y,bw,bh = map(float,line.split())
                        sizes[names[int(k)]].append((w*h*bw*bh)**.5*416/max(w,h))
                for n,a in sizes.items():
                    assert len(a)==details['boxes'][n]
                    summary.setdefault(n,{})[split] = dict(total=len(a),below_32=sum(t<32 for t in a))
    return summary

def collect(key, validation=False):
    folder = Path('Reports')/key
    workspace = Path('.codex-tmp/yolo-training/artifacts')/key
    p = read(folder/'preflight.json')
    r = read(folder/'resources.json')
    t = read(workspace/'report.json')
    job = 'validate' if validation else 'train'
    assert r['exitCode']==0 and not r['guardStop'] and not t['accepted_for_deployment']
    assert p['admittedForActualTraining'] and p['lighterTrainingExcluded']
    assert t['run_id']==key==p['runId']==r['runId']
    assert t['runner']==r['runnerSha256']==sha(Path('Tools')/(job+'_six_dev.py'))
    assert t['policy']==sha(Path('Tools/windows_statue_training_policy.py'))
    assert r['launcherSha256']==sha(Path('Tools')/(job+'_six_bounded.ps1'))
    if validation:
        assert t['status']=='VALIDATED_DEVELOPMENT_ONLY'
    else:
        assert t['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY'
        assert t['best']==sha(workspace/'best.pt')
        assert t['dev']==audit['dev_sha256'] and t['splits']==audit['profiles'][key.split('-')[0]]
        assert t['stats']['parameter_changed'] and t['stats']['optimizer_steps']>0
        assert len(t['metrics'])==p['limits']['epochs']==(1 if 'smoke' in key else 20)
    samples = t.pop('samples')
    t['resources'] = dict(start=p['checkedAtUtc'],seconds=r['seconds'],
        min_host_gib=min(s['freeRAMGiB'] for s in r['samples']),
        max_tree_mib=max(s['ownedTreeRSSMiB'] for s in r['samples']),
        min_gpu_bytes=min(s['gpu_free_bytes'] for s in samples),
        max_run_bytes=max(s['run_bytes'] for s in samples),
        max_artifact_bytes=max(s['artifact_bytes'] for s in samples))
    t['evidence'] = {f.name:sha(f) for f in (folder/'preflight.json',folder/'resources.json',
                              folder/'stdout.txt',folder/'stderr.txt',workspace/'report.json')}
    return t

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    audit = read(Path('Reports/dev-audit-20261218/check.json'))
    val = collect(sys.argv[1],True)
    fits = {}
    assert set(val['profiles'])==set(audit['profiles'])
    for profile,item in val['profiles'].items():
        fit = collect(profile+'-win-six-fit-20261218')
        assert item['best']==fit['best'] and item['valid']==fit['splits']['valid']
        assert set(item['classes'])==set(fit['names'])
        fits[profile] = fit
    smoke = collect('bugs-win-six-smoke-20261218')
    print(json.dumps(dict(smoke=smoke,fits=fits,validation=val,scale416=size_counts()),indent=2))

