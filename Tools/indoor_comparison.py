"""Run only the new fits on the same development photos as the 716 comparison."""
from indoor_dataset import out,prepare_indoor,prepare_716,pinned,require,Path,digest,json,save,canonical
from indoor_router import pins
from compare_candidates_716 import replay
from score_six_boxes import score
from windows_statue_training_policy import ROOT,RUNS
from collections import Counter
import math,sys

def resources(name,worker,launcher):
    data=json.loads((ROOT/'Reports'/name/'resources.json').read_text('utf-8-sig'))
    require(data['runId']==name and not data['guardStop'] and data['exitCode']==0 and data['samples'],name)
    require(data['runnerSha256']==digest(ROOT/'Tools'/worker) and data['launcherSha256']==digest(ROOT/'Tools'/launcher),name)
    return data

def fit(p,kind,base,meta):
    name=p+'-win-indoor-'+kind+'-20261219-1'
    folder=base/name
    a=json.loads((folder/'report.json').read_bytes())
    r=resources(name,'train_six_transfer.py','train_six_transfer_bounded.ps1')
    require(a['run_id']==name and a['runner']==r['runnerSha256'] and a['dev']==meta['dev_sha256'],name)
    require(a['dataset_helper']==digest(ROOT/'Tools/indoor_dataset.py') and a['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY' and not a['accepted_for_deployment'],name)
    require(digest(folder/'best.pt')==a['best']==digest(RUNS/name/'train/weights/best.pt'),name)
    epochs=1 if kind=='smoke' else 20
    require(a['splits']==meta['profiles'][p] and len(a['metrics'])==len(a['stats']['epochs'])==epochs,name)
    for split in ('train','valid'):
        require(a['loaded'][split]=={k:a['splits'][split][k] for k in ('images','classes')},name)
    require(a['stats']['parameter_changed'] and a['stats']['optimizer_steps']>0 and
            a['stats']['batches']==epochs*math.ceil(a['loaded']['train']['images']/4),name)
    return a

def previous(p):
    return json.loads(pinned(ROOT/f'Reports/{p}-716-results-20261219/comparison.json',pins[p]))['comparison']['runs']['candidate']

def validate(report,base,run,guard):
    report.update(prior=pins,profiles={},replay=digest(ROOT/'Tools/compare_candidates_716.py'))
    for p in pins:
        data,names,_=prepare_716(p)
        _,_,meta=prepare_indoor(p)
        a=fit(p,'fit',base,meta)
        prev=previous(p)
        old=json.loads(pinned(base/prev['trainingRun']/'report.json',prev['trainingReport']))
        require(old['best']==prev['best'] and old['options']==a['options'] and old['source']==a['source'],p)
        require(old['splits']['valid']==a['splits']['valid'] and old['names']==a['names']==names,p)
        prior=prev['router']
        require(prior['inputs']==report['inputs'],p)
        router=replay(p,data,names,base/a['run_id']/'best.pt',run,guard,prior['frames'])
        require(router['inputs']==prior['inputs'] and router['max_det']==prior['max_det']==8,p)
        report['profiles'][p]=dict(router=router,best=a['best'],dev=a['dev'],trainingRun=a['run_id'])
        require(prepare_indoor(p)[2]==meta,p)
        guard.check(force=True)

def check(name):
    base=ROOT/'.codex-tmp/yolo-training/artifacts'
    r=resources(name,'local_seat_replay.py','local_seat_replay.ps1')
    report=json.loads((base/name/'report.json').read_bytes())
    require(report['runner']==r['runnerSha256'] and report['helper']==digest(Path(__file__)) and report['run_id']==name,name)
    require(report['status']=='COMPARED_DEVELOPMENT_ONLY' and not report['accepted_for_deployment'] and report['prior']==pins,name)
    require(report['replay']==digest(ROOT/'Tools/compare_candidates_716.py'),name)
    for p in pins:
        _,names,meta=prepare_indoor(p)
        for kind in ['smoke','fit']:
            a=fit(p,kind,base,meta)
            save(out/(p+'-'+kind+'.json'),canonical(a))
        row=report['profiles'][p]
        require(a['best']==row['best'] and a['run_id']==row['trainingRun'] and a['dev']==row['dev'],p)
        prior=previous(p)['router']
        new=row['router']
        require(new['frames'].keys()==prior['frames'].keys(),p)
        for router in [prior,new]:
            totals={n:Counter() for n in names}
            for k,f in router['frames'].items():
                require(all(f[b]==prior['frames'][k][b] for b in ('image','truth')),k)
                counts=score(names,f['truth'],f['detections'])
                require(counts==f['counts'],k)
                for n in names:totals[n].update(counts[n])
            require(totals==router['classes'],p)
            print(p,router['classes'])
        row['changed']=[k for k,f in new['frames'].items() if f['counts']!=prior['frames'][k]['counts']]
        print(row['changed'])
    save(out/'comparison.json',canonical(report))

if __name__=='__main__':check(sys.argv[1])
