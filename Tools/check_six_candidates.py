"""Check the bounded loader result, package relative YAML and annotations only."""
from materialize_six_candidates import report,target,require,pinned,sha,canonical,json,save,ZipFile,BytesIO,Counter,Path
from zipfile import ZipInfo
import sys,yaml,re

def collect(run_id):
    require(re.fullmatch('six-win-val-[a-z0-9-]{4,48}',run_id),'run')
    run=Path('Reports')/run_id
    artifacts=Path('.codex-tmp/yolo-training/artifacts')/run_id
    pin='287c8aa77798cd06fea0233c560ed9235346205f5d7466e160918f691270c318'
    m=json.loads(pinned(report/'manifest.json',pin))
    result=json.loads((artifacts/'report.json').read_bytes())
    outer=json.loads((run/'resources.json').read_bytes())
    require(result['status']=='DATASET_READ_ONLY_CHECKED' and not result['training_started']
            and not result['accepted_for_deployment'] and result['manifest']==pin,'status')
    require(result['run']==outer['runId']==run_id and outer['exitCode']==0 and not outer['guardStop'],'launcher')
    require(result['runner']==outer['runnerSha256']==sha(Path('Tools/load_six_candidates.py').read_bytes()),'worker drift')
    require(outer['launcherSha256']==sha(Path('Tools/validate_six_bounded.ps1').read_bytes()),'launcher drift')
    require(result['profiles']==m['stats'] and outer['samples'] and result['samples'],'scope')
    excluded={t['key'] for t in m['excluded']}
    require(len(excluded)==14 and excluded.isdisjoint(t['key'] for t in m['records']),'holds')
    require(Counter(t['side'] for t in m['records'])==dict(train=620,valid=96),'counts')
    buf=BytesIO()
    with ZipFile(buf,'w') as z:
        for name,h in sorted(m['files'].items()):
            data=pinned(target/name,h)
            if name.endswith('.yaml'):
                config=yaml.safe_load(data)
                require(config==dict(train='train/images',val='valid/images',names=m['classes'][name.split('/')[0]]),name)
            elif not name.endswith('.txt'):continue
            z.writestr(ZipInfo(name),data)
    with ZipFile(BytesIO(buf.getvalue())) as z:
        require(not z.testzip() and len(z.namelist())==722,'package')
        for t in m['records']:
            f=t['path'].replace('/images/','/labels/').rsplit('.',1)[0]+'.txt'
            require(sha(z.read(f))==m['files'][f] and len(z.read(f).splitlines())==t['boxes'],f)
    save(report/'labels-yaml.zip',buf.getvalue())
    save(report/'loader.json',canonical(result))
    print(run_id,'readback matched; 716 labels, 6 configs')
if __name__=='__main__':collect(sys.argv[1])
