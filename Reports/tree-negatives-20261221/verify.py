from prepare import build,digest,Path,json
import shutil,sys,subprocess

d=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
plan=read(d/'plan.json')
assert plan==build()
r=read(d/'report.json')
guard=read(d/'resources.json')
assert r['plan_sha256']==digest(d/'plan.json') and r['status']=='DIAGNOSTIC_COMPLETED'
assert guard['runId']==r['admission']['run_id']=='tree-baseline-negatives-20261221'
assert r['admission']['owned_job_attached'] and r['protected_inputs_unchanged']
assert not guard['guardStop'] and guard['exitCode']==0 and not guard['trainingAttempted']
assert not any(r[k] for k in ['training_started','production_activated','device_validated','independent_project_accuracy'])
assert guard['launcherSha256']==digest(Path('Tools/tree_context_bounded.ps1'))
assert r['admission']['runner_sha256']==guard['runnerSha256']==digest(Path('Tools/tree_context.py'))
assert len(r['models'])==2
rows=plan['diagnostic_images']
assert r['input_hashes']=={x['source_path']:x['sha256'] for x in rows}
for spec,out in zip(plan['models'],r['models']):
    assert spec['sha256']==out['sha256'] and spec['name']==out['name']
    assert len(out['images'])==len(rows) and out['relevant_names'][str(out['tree_class_id'])]=='Tree'
    counts={}
    for row,img in zip(rows,out['images']):
        assert row['image_id']==img['image_id'] and len(img['predictions'])<=8
        entry=counts.setdefault(row['split'],dict(images=0,triggered=0))
        entry['images']+=1
        entry['triggered']+=int(any(b['confidence']>=.5 for b in img['predictions']))
    assert counts==out['totals_by_original_split']

negative={3:'trailing foliage in white pot',12:'striped rosette',20:'potted flowers',32:'six wall planters',41:'herb in pot',47:'broad leaves at window',56:'cluster of small pots',63:'bedside flowers',83:'lobby planters',96:'seated person and bottles',130:'kitchen dining table',143:'standing sculpture',149:'stone relief',150:'metal animal',151:'horse figurine',156:'museum animal vessel',176:'indoor shrine statue',183:'seated sculpture',216:'animal figurine'}
hold={0:'bonsai',4:'bonsai',6:'bonsai',8:'woody trunk',9:'tree-like branches',35:'outdoor foliage at left',44:'palm-like plant',45:'palm-like plant',61:'unclear small plant',95:'painted trees',111:'clipped tall plant',187:'distant vegetation'}
for i in [141,177,182,189,192,196,199,200,201,206,208]:hold[i]='visible outdoor trees'
for i in [149,150,151]:hold[i]=negative.pop(i)+' (same source group as 143)'
assert not negative.keys() & hold.keys()
records=[]
src=read(Path('Reports/six-ready-20261219/manifest.json'))
meta={x['key']:x for x in src['records']}
for i,row in enumerate(rows):
    scores={u['name']:max([b['confidence'] for b in u['images'][i]['predictions']],default=0) for u in r['models']}
    if max(scores.values())<.5:continue
    item=meta[row['image_id']]
    assert item['side']=='train'
    records.append(dict(index=i,key=item['key'],group=item['group'],image=row['sha256'],scores=scores,
        decision='negative_candidate' if i in negative else 'hold',reason=negative.get(i) or hold[i]))
assert {x['index'] for x in records}==set(negative)|set(hold)
assert len({records_i['group'] for records_i in records if records_i['index'] in negative})==len(negative)
base='d0f000a65393adb389ec3528dee42b461558ab08'
profile=subprocess.check_output(['git','show',base+':object-detection-demo/scene_profiles.json'])
assert json.loads(profile)['tree']['weights'] is None
review=dict(source=base,report=digest(d/'report.json'),resources=digest(d/'resources.json'),reviewed=len(records),
    negativeCount=len(negative),holdCount=len(hold),independentReview=False,approvedForDeployment=False,
    minSampledFreeGiB=min(s['freeRAMGiB'] for s in guard['samples']),records=records)
out=d/'review.json'
if out.exists():assert read(out)==review
else:out.write_text(json.dumps(review,indent=2)+'\n')
target=Path('D:/MagicMRTraining/yolo-cuda-20261118/datasets')/('tree-negatives-'+digest(out)[:12])/'train'
if '--stage' in sys.argv:
    assert not target.parent.exists() and shutil.disk_usage(target.parents[1]).free>25*1024**3
    for folder in ['images','labels']:(target/folder).mkdir(parents=True)
    for i in negative:
        row=rows[i]
        shutil.copyfile(row['source_path'],target/'images'/(row['sha256']+'.jpg'))
        (target/'labels'/(row['sha256']+'.txt')).touch(exist_ok=False)
if target.exists():
    assert len(list(target.rglob('*')))==2*len(negative)+2
    for i in negative:
        h=rows[i]['sha256']
        assert digest(target/'images'/(h+'.jpg'))==h and (target/'labels'/(h+'.txt')).read_bytes()==b''
print(len(records),len(negative),len(hold),review['minSampledFreeGiB'],target,target.exists())