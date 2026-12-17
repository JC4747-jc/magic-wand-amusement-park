"""Re-score all development comparisons from the pinned YOLO archive."""
import json, hashlib, io, zipfile, math
from pathlib import Path
from PIL import Image
from score_six_boxes import score, iou

ROOT = Path('.codex-tmp/yolo-training')
BASE = Path('Reports/six-win-compare-20261218/comparison.json')


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def read(path):
    return json.loads(path.read_bytes().decode('utf-8-sig'))


def evidence(key, kind):
    folder = Path('Reports')/key
    artifact = ROOT/'artifacts'/key
    path = artifact/'report.json'
    r = read(path)
    guard = read(folder/'resources.json')
    assert not guard['guardStop'] and guard['exitCode']==0
    assert not r['accepted_for_deployment'] and guard['runId']==key==r['run_id']
    assert r['runner']==guard['runnerSha256']==sha(Path('Tools')/(kind+'.py'))
    launcher = kind.removesuffix('_dev')+'_bounded.ps1'
    assert guard['launcherSha256']==sha(Path('Tools')/launcher)
    assert r['policy']==sha(Path('Tools/windows_statue_training_policy.py'))
    if kind.startswith('train'):
        assert r['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY'
        assert r['best']==sha(artifact/'best.pt')
        epochs = 1 if 'smoke' in key else 20
        assert r['stats']['parameter_changed'] and r['stats']['optimizer_steps']>0
        assert r['stats']['batches']==epochs*math.ceil(r['splits']['train']['images']/4)
        assert len(r['metrics'])==epochs
    else:
        assert r['status']=='COMPARED_DEVELOPMENT_ONLY'
    samples = r.pop('samples')
    r['receipt'] = dict(start=read(folder/'preflight.json')['checkedAtUtc'],seconds=guard['seconds'],
        min_ram_gib=min(t['freeRAMGiB'] for t in guard['samples']),
        max_tree_mib=max(t['ownedTreeRSSMiB'] for t in guard['samples']),
        min_free_gpu_bytes=min(t['gpu_free_bytes'] for t in samples),
        hashes={f.name:sha(f) for f in (path,folder/'resources.json',folder/'stdout.txt',folder/'stderr.txt',folder/'preflight.json')})
    return r


def check_frames(z,profile,entry,config):
    names = json.loads(z.read(profile+'/data.yaml').split(b'names: ')[1])
    totals = {name:dict(tp=0,fp=0,fn=0) for name in names}
    replay = {name:dict(tp=0,fp=0,fn=0) for name in names}
    removed = {}
    images = [n for n in z.namelist() if n.startswith(profile+'/valid/images/')]
    assert {Path(n).stem for n in images}==set(entry['frames'])
    for image in images:
        stem = Path(image).stem
        frame = entry['frames'][stem]
        raw = z.read(image)
        assert hashlib.sha256(raw).hexdigest()==frame['image']
        w,h = Image.open(io.BytesIO(raw)).size
        truth = []
        for line in z.read(profile+'/valid/labels/'+stem+'.txt').splitlines():
            k,x,y,bw,bh = map(float,line.split())
            truth.append((names[int(k)],[(x-bw/2)*w,(y-bh/2)*h,(x+bw/2)*w,(y+bh/2)*h]))
        for name,conf,(l,t,r,b) in frame['detections']:
            assert name in names and config['conf']<=conf<=1 and 0<=l<r<=w and 0<=t<b<=h
        counts = score(names,truth,frame['detections'])
        assert frame['counts']==counts
        # Replay already truncated outputs only. Do not infer results of changing network NMS.
        kept = []
        for prediction in sorted(frame['detections'],key=lambda row:-row[1]):
            if any(p[0]==prediction[0] and iou(p[2],prediction[2])>.5 for p in kept):
                removed[stem] = removed.get(stem,0)+1
            else:
                kept.append(prediction)
        after = score(names,truth,kept)
        for n in counts:
            for k,v in counts[n].items():
                totals[n][k]+=v
                replay[n][k]+=after[n][k]
    assert totals==entry['classes']
    return dict(classes=replay,removed=removed)


def main():
    assert sha(BASE)=='d2318e60749af3f413604f14c936a4785692d083b11fa36c43b389545b583122'
    prior = read(BASE)
    archive = ROOT/'six-dev-20261218.zip'
    dev = sha(archive)
    assert dev=='7aaffa9e2d80b43926dea3e2dce4c82fb723a2075805c1199bb61c1dedd3acaa'
    result = dict(prior=sha(BASE),smoke=evidence('bugs-win-transfer-smoke-20261218','train_six_transfer'),
                  fits={},comparisons={})
    with zipfile.ZipFile(archive) as z:
        for p,old in prior['profiles'].items():
            fit = evidence(p+'-win-transfer-20261218','train_six_transfer')
            comp = evidence('six-win-compare-transfer-'+p+'-20261218','compare_six_dev')
            assert comp['transfer_fit']==fit['receipt']['hashes']['report.json'] and fit['dev']==dev
            assert comp['settings']==prior['settings'] and comp['inputs']==prior['inputs']
            entry = comp['profiles'][p]
            assert entry['candidate']['sha256']==fit['best']
            for item in (entry['candidate'],old['candidate'],old['baseline'],entry['baseline']):
                if item['status']=='OK':
                    item['post_filter_05']=check_frames(z,p,item,comp['settings'])
                else:
                    assert item['status'].startswith('SCENE_NOT_CONFIGURED')
            assert old['baseline']['status']==entry['baseline']['status']
            if 'frames' in old['baseline']:
                assert old['baseline']['classes']==entry['baseline']['classes']
                assert old['baseline']['sha256']==entry['baseline']['sha256']
            result['fits'][p]=fit
            result['comparisons'][p]=comp
    assert len(result['fits'])==6
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    main()

