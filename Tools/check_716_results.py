"""Verify a development experiment, keeping checkpoints and raw logs local."""
from windows_statue_training_policy import ROOT,RUNS,digest
from six_inventory import canonical,save,require,json,Path,Counter
import sys,math

def collect(profile,comparison):
    dest=Path('Reports')/(profile+'-716-results-20261219')
    artifacts=ROOT/'.codex-tmp/yolo-training/artifacts'
    reports={}
    for kind,name in [('smoke',profile+'-win-716-smoke-20261219'),
                      ('fit',profile+'-win-716-fit-20261219'),('comparison',comparison)]:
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
            require(c['dev']==reports['fit']['dev']==reports['smoke']['dev'],kind)
            require(c['runs']['candidate']['best']==reports['fit']['best'],kind)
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
