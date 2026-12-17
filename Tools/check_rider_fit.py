"""Compare local development fits without touching the blind test set."""
from pathlib import Path
from zipfile import ZipFile
import json,hashlib,io
from PIL import Image
from score_six_boxes import score

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def read(p):
    return json.loads(p.read_bytes().decode('utf-8-sig'))

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    data=Path('.codex-tmp/yolo-training')
    artifacts=data/'artifacts'
    out=Path('Reports/rider-fit-20261218')
    out.mkdir(exist_ok=True)
    evidence=dict(deployment=False,independent_review=False,runs={},frames={},summary={},
                  scorer=digest(Path('Tools/score_six_boxes.py')),checker=digest(Path(__file__)))
    def verified(run,script):
        path=artifacts/run/'report.json'
        d=read(path)
        res=Path('Reports')/run/'resources.json'
        g=read(res)
        assert g['exitCode']==0 and not g['guardStop'] and d['run_id']==g['runId']==run
        revision={'six-win-scale-20261218-1':'8e8ea5ce','six-win-scale-overlap-20261218-1':'5451745c',
                  'six-win-scale-groups-transfer-20261218-v2':'cdfa52f3'}.get(run)
        if revision:
            import subprocess
            source=subprocess.check_output(['git','show',revision+':Tools/'+script+'.py'])
            expected=hashlib.sha256(source).hexdigest()
        else:
            expected=digest(Path('Tools/'+script+'.py'))
        assert d['runner']==g['runnerSha256']==expected,run
        assert g['launcherSha256']==digest(Path('Tools/'+script+'_bounded.ps1'))
        assert not d['accepted_for_deployment']
        evidence['runs'][run]=dict(report=digest(path),resources=digest(res),seconds=g['seconds'],
          runner=d['runner'],launcher=g['launcherSha256'],sampled_min_ram_gib=min(s['freeRAMGiB'] for s in g['samples']))
        return d
    fit=verified('statue-win-rider-20261218','train_statue_rider')
    probe=verified('six-win-scale-rider-20261218','probe_statue_rider')
    assert fit['best']==probe['weight']==digest(artifacts/fit['run_id']/'best.pt')
    assert probe['rider_fit']==evidence['runs'][fit['run_id']]['report']
    assert fit['stats']['parameter_changed'] and fit['stats']['batches']==460 and len(fit['metrics'])==20
    assert fit['observed']['images']==1780 and fit['observed']['multi']>0
    assert fit['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY' and probe['status']=='SCALE_DEVELOPMENT_ONLY'
    assert probe['excluded']==['geo-5453542']
    audit=Path('Reports/statue-rider-20261218/audit.json')
    assert digest(audit)==probe['audit']
    package=data/'statue-rider-dev-20261218.zip'
    assert digest(package)==fit['dev']==read(audit)['candidate']
    evidence.update(fit={k:fit[k] for k in ('source','dev','options','observed','splits','best','policy','torch','ultralytics')},
                    audit=probe['audit'],service=probe['inputs'])
    old={}
    for suffix in ('20261218-1','groups-transfer-20261218-v2','overlap-20261218-1'):
        baseline=verified('six-win-scale-'+suffix,'probe_statue_scale')
        assert baseline['inputs']==probe['inputs']
        assert evidence.setdefault('previous_weight',baseline['weight'])==baseline['weight']
        prev=baseline['probes']['640-0.399']
        assert not (old.keys() & prev.keys())
        old.update(prev)
    trial=probe['probes']['640-0.399']
    assert len(old)==34 and trial.keys()==old.keys()
    with ZipFile(package) as z:
        for k,row in trial.items():
            split=row['split']
            if split in ('groups','overlap'):
                entry=probe['adapters'][split]['sources'][k]
                source=entry['source']
                w,h=source['size']
                assert read(audit)['photos'][k]['image']==source['sha256']
                lines=entry['yolo']
                assert old[k]['split']=='diagnostic'
            else:
                assert split==old[k]['split'] and split in ('train','valid')
                w,h=Image.open(io.BytesIO(z.read(f'statue/{split}/images/{k}.jpg'))).size
                lines=z.read(f'statue/{split}/labels/{k}.txt').decode().splitlines()
            gt=[]
            for line in lines:
                c,x,y,a,b=map(float,line.split())
                gt.append((fit['names'][int(c)],[(x-a/2)*w,(y-b/2)*h,(x+a/2)*w,(y+b/2)*h]))
            assert len(row['before_filter'])==row['raw']
            raw=score(fit['names'],gt,row['before_filter'])
            post=score(fit['names'],gt,row['predictions'])
            assert post==row['counts']
            if 'predictions' in old[k]:assert score(fit['names'],gt,old[k]['predictions'])==old[k]['counts']
            counts=dict(previous=old[k]['counts'],raw=raw,current=post)
            evidence['frames'][k]=dict(split=split,counts=counts,targets=gt,raw=row['before_filter'],current=row['predictions'])
            summary=evidence['summary'].setdefault(split,{})
            for model,c in counts.items():
                totals=summary.setdefault(model,dict(tp=0,fp=0,fn=0))
                for name in fit['names']:
                    assert c[name]['tp']+c[name]['fn']==sum(label==name for label,_ in gt)
                    for metric in totals:totals[metric]+=c[name][metric]
    print(evidence['summary'])
    (out/'comparison.json').write_bytes((json.dumps(evidence,indent=2)+'\n').encode())

if __name__=='__main__':main()
