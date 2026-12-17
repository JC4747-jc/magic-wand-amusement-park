"""Recompute validation and probe metrics separately, including matched baseline."""
from review_room_bunks import ROOT,REPLAY,RUN,PIN,pinned,Path,json,build,require,score,CLASSES
from prepare_room_bunks import save,PROBE
from assemble_six_r2 import digest,Counter,sha
from collections import defaultdict

def verify():
    doc=json.loads(pinned(REPLAY,RUN))
    base=json.loads(pinned(Path('Reports/overlap-stress-20261218/replay.json'),'ef348c7e1330caab358e31c6f442dbdf21a96960907a68af8fa79c1f2f001a6a'))
    require(doc['settings']==base['settings'] and doc['inputs']==base['inputs'],'service')
    require(doc['runner']==digest(Path('Tools/replay_r2_pairs.py')),'runner')
    data,page=build()
    valid={'room/valid/images/'+r['key'][5:]+'.jpg':r for r in data['rows'] if r['split']=='valid'}
    probes={str(r['id']):r for r in json.loads(pinned(PROBE,doc['manifest']))['records']}
    for k,r in probes.items():
        a=r['profile']
        require(doc['profiles'][a]['r2']['frames'][k]==base['profiles'][a]['r2']['frames'][k],k)
    results={}
    fit={}
    for mode in ('r2','bunks'):
        key='room-win-'+mode
        folder=ROOT/'artifacts'/(key+'-20261218-1')
        fit[mode]=t=json.loads(pinned(folder/'report.json',doc['fits'][key]))
        require(t['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY' and not t['accepted_for_deployment'],mode)
        report=doc['profiles']['room'][mode]
        require(report['sha256']==t['best']==digest(folder/'best.pt'),mode)
        require(t['options']['epochs']==len(t['metrics'])==20 and t['stats']['parameter_changed'],mode)
        require(t['stats']['optimizer_steps']==t['stats']['batches']==(340 if mode=='r2' else 400),mode)
        require(set(report['frames'])==set(valid)|{k for k,r in probes.items() if r['profile']=='room'},mode)
        stats=defaultdict(lambda:defaultdict(Counter))
        for k,f in report['frames'].items():
            if k in valid:
                gt=valid[k]['gt']
                require(f['image']==valid[k]['image'] and f['split']=='valid',k)
                side='valid'
            else:
                r=probes[k]
                gt=[[c,b] for c,*b in r['boxes']]
                require(f['image']==r['sha256'] and f['split']==r['role'],k)
                side='probe'
            scores=score(CLASSES['room'],gt,f['detections'])
            for n,c in scores.items():
                if side=='probe':
                    if f['split']=='pair_only':del c['fp']
                    stats[side][n].update(tp=c['tp'],fn=c['fn'])
                else:stats[side][n].update(c)
            require(scores==f['counts'],k)
        results[mode]=stats
    for k in ('source','policy','options','torch','ultralytics','names','gpu'):
        require(fit['bunks'][k]==fit['r2'][k],k)
    require(fit['bunks']['dev']==PIN and fit['r2']['dev']==doc['archive'],'inputs')
    require(fit['bunks']['runner']==digest(Path('Tools/train_six_r2.py')),'fit runner')
    return dict(scores=results,review_sha256=sha(page),replay=RUN,fit_reports=doc['fits'],
                independent_review=False,deployment=False)

if __name__=='__main__':
    report=verify()
    dest=Path('Reports/room-bunks-fit-20261218')
    save(dest/'scores.json',json.dumps(report,sort_keys=True,indent=2).encode()+b'\n')
    save(dest/'replay.json',pinned(REPLAY,RUN))
    fit=ROOT/'artifacts/room-win-bunks-20261218-1/report.json'
    save(dest/'fit.json',pinned(fit,report['fit_reports']['room-win-bunks']))
    print(digest(dest/'scores.json'))
