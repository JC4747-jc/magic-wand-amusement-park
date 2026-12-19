"""Bounded, offline Ultralytics data readback. No weights, optimizer, or training."""
from windows_statue_training_policy import ROOT,RUNS,TrainingGuard,digest,load_admission,host_memory
from collections import Counter
import argparse,json,os,socket
from pathlib import Path
from tempfile import TemporaryDirectory

room_additions=('dining-3520883efcf4','chair-extra-r1')

def portable_configs(root,base,extra,classes,probe=False,expanded=False):
    source='chair-review-20261219/portable-731' if expanded else 'portable-725-20261219/portable-725'
    folder=root/Path(source).name
    folder.mkdir(exist_ok=True)
    assert folder.resolve()==folder
    configs={}
    for p in classes:
        src=ROOT/'Reports'/source/(p+'.yaml')
        dst=folder/src.name
        assert dst.resolve()==dst
        if not dst.exists():
            with dst.open('xb') as out:
                out.write(src.read_bytes())
        assert digest(dst)==digest(src)
        if probe:
            for path in expected_paths(root,base,extra,p,expanded).values():
                for item in path if isinstance(path,list) else [path]:
                    Path(item).mkdir(parents=True)
        configs[p]=dst
    return configs

def expected_paths(root,base,extra,p,expanded=False):
    train=str(root/base/p/'train/images')
    if p in ('room','plant'):
        train=[train,str(root/extra/p/'images')]
    if expanded:
        if p=='room':train.extend(str(root/d/'images') for d in room_additions)
        if isinstance(train,str):train=[train]
    return dict(train=train,val=str(root/base/p/'valid/images'))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--portable',action='store_true')
    parser.add_argument('--expanded',action='store_true')
    for name in ['run-id','nonce','admission','experiment','epochs']:
        parser.add_argument('--'+name,required=True)
    a=parser.parse_args()
    if a.expanded and not a.portable:parser.error('--expanded requires --portable')
    if not __debug__:raise ValueError('Assertions required')
    receipt=load_admission(a.admission,a.run_id,a.nonce,os.getpid(),digest(__file__))
    assert a.experiment==receipt['experiment']=='six-data' and a.epochs=='0' and receipt['requested_epochs']==0
    assert a.run_id.startswith('six-win-val-') and host_memory()>=6*1024**3
    run=RUNS/a.run_id
    work=ROOT/'.codex-tmp/yolo-training/artifacts'/a.run_id
    run.mkdir()
    work.mkdir(parents=True)
    os.environ.update(YOLO_OFFLINE='true',YOLO_CONFIG_DIR=str(run/'config'),TORCH_HOME=str(run/'torch-home'),
                      OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',YOLO_VERBOSE='false')
    def offline(*args,**kwargs):raise RuntimeError('Offline dataset audit')
    socket.create_connection=socket.socket.connect=socket.socket.connect_ex=offline
    from materialize_six_candidates import target,report
    manifest=report/'manifest.json'
    pin=digest(manifest)
    assert pin=='287c8aa77798cd06fea0233c560ed9235346205f5d7466e160918f691270c318'
    m=json.loads(manifest.read_bytes())
    trees={target:m['files']}
    audit={}
    if a.portable:
        extra=target.parent/'indoor-extra-61b8e9fa31b6'
        overlay=ROOT/'Reports/indoor-fit-20261219/manifest.json'
        overlay_pin=digest(overlay)
        assert overlay_pin=='b041a407b0738050cbedb20ce4f1d9cd10a0f92a92e2cf6f13c85951ff8906ab'
        data=json.loads(overlay.read_bytes())
        trees[extra]=data['files']
        m['stats'].update(data['profiles'])
        for name in data['files']:
            if '/images/' in name:
                label=(extra/name.replace('/images/','/labels/')).with_suffix('.txt')
                m['records'].append(dict(key=name,path=str(extra/name),side='train',
                                         boxes=len(label.read_bytes().splitlines())))
        assert len(m['records'])==725
        configs=portable_configs(target.parent,target.name,extra.name,m['classes'],expanded=a.expanded)
        audit=dict(extraManifest=overlay_pin,configs={p:digest(f) for p,f in configs.items()})
        if a.expanded:
            audit['roomManifests']={}
            for folder,batch,h in zip(room_additions,('dining-fit','chair-review'),
                    ('ea75e3b3970cf4354389db50e98a49d9e3795949a5fd33d11e4d876158f931b6',
                     'b1ead4999fb4a842bf801a31f3f8f2b1d9e2b3810441268d9a0f4d2538404673'),strict=True):
                file=ROOT/'Reports'/(batch+'-20261219')/'manifest.json'
                assert digest(file)==h
                audit['roomManifests'][batch]=h
                layer=json.loads(file.read_bytes())
                directory=target.parent/folder
                trees[directory]=layer['files']
                for name in layer['files']:
                    if name.startswith('images/'):
                        label=(directory/'labels'/Path(name).name).with_suffix('.txt')
                        m['records'].append(dict(key='room/'+name,path=str(directory/name),side='train',
                                                 boxes=len(label.read_bytes().splitlines())))
            assert len(m['records'])==731 and audit['configs']==layer['configs']
            assert m['stats']['room']['valid']==layer['profiles']['room']['valid']
            m['stats']['room']=layer['profiles']['room']
            assert m['stats']==layer['profiles']
    def verify_files():
        for tree,files in trees.items():
            assert {p.relative_to(tree).as_posix() for p in tree.rglob('*') if p.is_file()}==set(files)
            for name,h in files.items():
                assert (tree/name).resolve()==tree/name and digest(tree/name)==h,name
        if a.portable:
            assert audit['configs']=={p:digest(f) for p,f in configs.items()}
    verify_files()
    import cv2,torch,psutil,ultralytics
    from ultralytics.data import dataset,utils
    from ultralytics.utils import events
    events.events.enabled=False
    torch.set_num_threads(1)
    cv2.setNumThreads(1)
    assert ultralytics.__version__=='8.4.212' and torch.__version__=='2.14.1+cu126'
    guard=TrainingGuard(run,work,torch,psutil)
    guard.check(force=True)
    # Suppress font fetching and disk caches. Force a new scan of the isolated tree.
    utils.check_font=lambda *a,**kw:None
    dataset.NUM_THREADS=1
    def memory_cache(prefix,path,cache,version):
        cache['version']=version
    dataset.save_dataset_cache_file=memory_cache
    if a.portable:
        with TemporaryDirectory(dir=run,prefix='path probe ') as temp:
            root=Path(temp)
            for p,f in portable_configs(root,target.name,extra.name,m['classes'],True,a.expanded).items():
                test=utils.check_det_dataset(str(f),autodownload=False)
                assert digest(f)==audit['configs'][p]
                for key,value in expected_paths(root,target.name,extra.name,p,a.expanded).items():
                    assert test[key]==value,(p,key,test[key],value)
            audit['relocation']='six configs resolved in separate empty directory tree with spaces'
    results={}
    for p,names in m['classes'].items():
        config=utils.check_det_dataset(str(configs[p] if a.portable else target/p/'data.yaml'),autodownload=False)
        assert config['names']==dict(enumerate(names))
        results[p]={}
        for side,key in [('train','train'),('valid','val')]:
            truth={str(target/t['path']):t['boxes'] for t in m['records'] if t['side']==side and t['key'].startswith(p+'/')}
            expected=expected_paths(target.parent,target.name,extra.name,p,a.expanded)[key] if a.portable else str(target/p/side/'images')
            assert config[key]==expected
            ds=dataset.YOLODataset(img_path=config[key],data=config,augment=False,cache=False,
                                   imgsz=640,batch_size=1,task='detect')
            assert len(ds)==len(truth) and set(ds.im_files)==set(truth)
            count=Counter()
            empty=0
            for i in range(len(ds)):
                guard.check()
                b=ds[i]
                n=truth[b['im_file']]
                assert tuple(b['img'].shape)==(3,640,640) and b['img'].dtype==torch.uint8
                assert tuple(b['bboxes'].shape)==(n,4) and b['cls'].numel()==n
                assert torch.isfinite(b['bboxes']).all() and (b['bboxes'][:,2:]>0).all()
                count.update(names[int(j)] for j in b['cls'].flatten().tolist())
                empty+=int(n==0)
            actual=dict(images=len(ds),classes=dict(count),empty=empty)
            assert actual==m['stats'][p][side],(p,side,actual)
            results[p][side]=actual
            del ds
        guard.check(force=True)
    verify_files()
    result=dict(status='DATASET_READ_ONLY_CHECKED',accepted_for_deployment=False,training_started=False,
                manifest=pin,runner=digest(__file__),run=a.run_id,torch=torch.__version__,**audit,
                ultralytics=ultralytics.__version__,profiles=results,samples=list(guard.samples))
    (work/'report.json').write_text(json.dumps(result,indent=2),encoding='utf8')
if __name__=='__main__':main()
