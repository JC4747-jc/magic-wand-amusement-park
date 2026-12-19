"""Verify a development experiment, keeping checkpoints and raw logs local."""
from windows_statue_training_policy import ROOT,RUNS,digest
from six_inventory import canonical,save,require,json,Path,Counter
import sys,math

def verify_router(profile,c,artifacts):
    from score_six_boxes import score
    names=c['names']
    tags={'prior','candidate'}
    if profile=='pet':
        tags.add('occlusion')
    if profile=='statue':
        tags.update(('rider','pack'))
    if profile in ('room','tree'):
        tags.add('r2')
    if profile in ('tree','plant'):
        tags.add('confusers')
    if profile=='plant':
        tags.add('interior')
    require(set(c['runs'])==tags,'baseline coverage')
    reference=c['runs']['candidate']['router']['frames']
    for tag,v in c['runs'].items():
        fit=artifacts/v['trainingRun']
        require(digest(fit/'report.json')==v['trainingReport'] and digest(fit/'best.pt')==v['best'],tag)
        router=v['router']
        frames=router['frames']
        require(frames.keys()==reference.keys()==v['byImage'].keys(),tag)
        totals={n:Counter() for n in names}
        for key,f in frames.items():
            require(all(f[k]==reference[key][k] for k in ('image','truth')),key)
            counts=score(names,f['truth'],f['detections'])
            require(counts==f['counts'] and len(f['detections'])<=router['max_det'],key)
            for n in names:
                totals[n].update(counts[n])
        require(totals==router['classes'],tag)
        for n,t in totals.items():
            require(t['tp']+t['fn']==c['valid']['classes'][n],n)
        if tag in ('r2','confusers','interior'):
            old=json.loads((ROOT/'Reports/six-r2-groups-20261218/paired.json').read_bytes())['replay']['profiles'][profile][tag]
            require(len(old['frames'])==len(frames),'historical frame count')
            require(old['sha256']==v['best'] and old['classes']==totals,'historical R2')
            for key,f in old['frames'].items():
                now=frames[Path(key).stem]
                require(f['image']==now['image'] and f['counts']==now['counts'],key)

def collect(profile,comparison):
    dest=Path('Reports')/(profile+'-716-results-20261219')
    artifacts=ROOT/'.codex-tmp/yolo-training/artifacts'
    reports={}
    for kind,name in [('smoke',profile+'-win-716-smoke-20261219'),
                      ('fit',profile+'-win-716-fit-20261219'),('comparison',comparison)]:
        if profile=='statue' and kind!='comparison':
            continue
        folder=Path('Reports')/name
        resources=json.loads((folder/'resources.json').read_text('utf-8-sig'))
        run=artifacts/name
        report=json.loads((run/'report.json').read_bytes())
        require(report['run_id']==resources['runId']==name and not report['accepted_for_deployment'],name)
        require(not resources['guardStop'] and resources['exitCode']==0 and resources['samples'],name)
        launcher,worker=('validate_six_bounded','validate_six_dev') if kind=='comparison' else ('train_six_transfer_bounded','train_six_transfer')
        require(resources['launcherSha256']==digest(ROOT/'Tools'/(launcher+'.ps1')),name)
        require(report['runner']==resources['runnerSha256']==digest(ROOT/'Tools'/(worker+'.py')),name)
        if kind!='comparison':
            require(report['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY',kind)
            require(digest(run/'best.pt')==report['best']==digest(RUNS/name/'train/weights/best.pt'),kind)
            epochs=1 if kind=='smoke' else 20
            s=report['stats']
            require(len(report['metrics'])==len(s['epochs'])==epochs,kind)
            require(s['parameter_changed'] and s['optimizer_steps']>0 and
                    s['batches']==math.ceil(report['splits']['train']['images']/4)*epochs,kind)
        else:
            require(report['status']=='VALIDATED_DEVELOPMENT_ONLY' and report['helper']==digest(ROOT/'Tools/compare_candidates_716.py'),kind)
            c=report['comparison']
            if profile=='statue':
                from compare_candidates_716 import verify_pose,prepare_716
                data,_,meta=prepare_716(profile)
                require(c['dev']==meta['dev_sha256'] and c['reuse']==verify_pose(data,artifacts.parent/'statue-pose-dev-20261218.zip'),kind)
                require(c['runs']['candidate']['trainingRun']=='statue-win-pose-20261218',kind)
            else:
                require(c['dev']==reports['fit']['dev']==reports['smoke']['dev'],kind)
                require(c['runs']['candidate']['best']==reports['fit']['best'],kind)
            if 'router' in c['runs']['candidate']:
                verify_router(profile,c,artifacts)
            for value in c['runs'].values():
                matrix=value['confusion']
                for i,row in enumerate(matrix):
                    for j,n in enumerate(row):
                        require(n==sum(x[i][j] for x in value['byImage'].values()),'matrix')
        reports[kind]=report
        save(dest/(kind+'.json'),canonical(report))
        print(kind,round(resources['seconds'],2),min(x['freeRAMGiB'] for x in resources['samples']),
              max(x['ownedTreeRSSMiB'] for x in resources['samples']),report.get('best','')[:12])
if __name__=='__main__':collect(*sys.argv[1:])
