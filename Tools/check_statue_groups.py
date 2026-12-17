"""Re-score the paired real-photo diagnostics and export labels without images."""
import io,json,zipfile
from pathlib import Path
from statue_groups import ROOT,records,PIN
from train_six_dev import digest
from score_six_boxes import score,iou

out=ROOT/'Reports/statue-groups-20261218'
audit=out/'audit.json'
models={'transfer':'statue-win-transfer-20261218','mosaic':'statue-win-mosaic-20261218'}
artifacts=ROOT/'.codex-tmp/yolo-training/artifacts'
read=lambda p:json.loads(p.read_bytes().decode('utf-8-sig'))

def main():
    idx=ROOT/'Reports/six-active-20261218/index.json'
    assert digest(idx)=='de73dd6bc8a9ddba458b0221a1e662bea6ff6792af6331368b66513d54c6f740'
    old,=[r for r in read(idx)['records'] if r['id']=='geo-7189737']
    rows=records()
    assert old['split']=='train' and old['source_group']=='author-name:'+rows['geo-5453542'][0]['author'].casefold()
    excluded={'geo-5453542'}
    files={}
    comparison={}
    for model,run in models.items():
        key='six-win-scale-groups-'+model+'-20261218-v2'
        logs=ROOT/'Reports'/key
        guard=read(logs/'resources.json')
        path=artifacts/key/'report.json'
        report=read(path)
        assert guard['exitCode']==0 and not guard['guardStop'] and guard['runId']==report['run_id']==key
        assert guard['runnerSha256']==report['runner']==digest(ROOT/'Tools/probe_statue_scale.py')
        assert guard['launcherSha256']==digest(ROOT/'Tools/probe_statue_scale_bounded.ps1')
        assert not report['accepted_for_deployment'] and report['status']=='SCALE_DEVELOPMENT_ONLY'
        assert report['adapter']==digest(ROOT/'Tools/statue_groups.py') and report['annotations']==PIN
        assert report['weight']==digest(artifacts/run/'best.pt') and report['audit']==digest(audit)
        assert set(report['excluded'])==excluded
        trial=report['probes']['640-0.399']
        assert set(trial)==set(rows)-excluded
        totals={n:dict(tp=0,fp=0,fn=0) for n in ('Statue','BronzeBeast')}
        for k,(src,boxes) in rows.items():
            item=report['sources'][k]
            assert item['source']==src
            file=artifacts/key/'diagnostic/labels'/(k+'.txt')
            assert digest(file)==item['label_sha256']
            assert file.read_text().splitlines()==item['yolo']
            if k in excluded:continue
            name='diagnostic/labels/'+k+'.txt'
            assert files.setdefault(name,file.read_bytes())==file.read_bytes()
            preds=trial[k]['predictions']
            before=trial[k]['before_filter']
            assert len(before)==trial[k]['raw']
            trial[k]['raw_counts']=score(totals,[(n,b) for n,*b in boxes],before)
            actual=score(totals,[(n,b) for n,*b in boxes],preds)
            assert actual==trial[k]['counts']
            trial[k]['best_same_class_iou']=[max((iou(box,b) for n,_,b in preds if n==label),default=0)
                                              for label,*box in boxes]
            for n in totals:
                for metric,v in actual[n].items():totals[n][metric]+=v
        report.update(counts=totals,original_report=digest(path),resources=digest(logs/'resources.json'))
        comparison[model]=report
    assert comparison['transfer']['inputs']==comparison['mosaic']['inputs']
    assert len(files)==8 and sum(not v for v in files.values())==5
    files['classes.txt']=b'Statue\nBronzeBeast\n'
    files['sources.json']=json.dumps({k:row for k,(row,_) in rows.items() if k not in excluded},
                                     ensure_ascii=False,indent=2).encode()
    files['README.txt']=b'Diagnostic only. No photos. Not approved for training or test. Empty label = negative control.\n'
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w') as z:
        for n,v in sorted(files.items()):z.writestr(zipfile.ZipInfo(n),v)
    with zipfile.ZipFile(stream) as z:
        assert z.testzip() is None and {n:z.read(n) for n in z.namelist()}==files
    package=out/'labels.zip'
    if package.exists():assert package.read_bytes()==stream.getvalue()
    else:package.write_bytes(stream.getvalue())
    print(json.dumps(dict(models=comparison,labels_sha256=digest(package),training_approved=False),indent=2))

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    main()
