"""Build a local review page tied to the actual 716 labels and development replays."""
from materialize_six_candidates import plan,target,verify,require,pinned,sha,canonical,save,template,PAGE,Path,json,Counter,guard
from review_distance import intake
from check_716_results import verify_router
from score_six_boxes import score
from windows_statue_training_policy import digest,ROOT
import re,sys
out=Path('Reports/six-review-716-20261219')
page=PAGE.with_name('six-review-716.html')
manifest='287c8aa77798cd06fea0233c560ed9235346205f5d7466e160918f691270c318'
def comparisons():
    artifacts=ROOT/'.codex-tmp/yolo-training/artifacts'
    run='six-win-val-bugs716-20261219-2'
    new=json.loads((artifacts/run/'report.json').read_bytes())
    res=json.loads((Path('Reports')/run/'resources.json').read_text('utf-8-sig'))
    require(new['status']=='VALIDATED_DEVELOPMENT_ONLY' and not new['accepted_for_deployment'] and
        new['run_id']==run==res['runId'] and res['exitCode']==0 and not res['guardStop'] and res['samples'],'run')
    require(new['helper']==digest(Path('Tools/compare_candidates_716.py')) and
        new['runner']==res['runnerSha256']==digest(Path('Tools/validate_six_dev.py')) and
        res['launcherSha256']==digest(Path('Tools/validate_six_bounded.ps1')),'runner')
    verify_router('bugs',new['comparison'],artifacts)
    old=json.loads(Path('Reports/bugs-716-results-20261219/comparison.json').read_bytes())['comparison']
    for tag,v in new['comparison']['runs'].items():
        require(all(v[k]==old['runs'][tag][k] for k in ['best','classes','confusion','byImage']),'validator drift')
    save(out/'bugs.json',canonical(new))
    return out/'bugs.json'

def build():
    guard()
    credits,hold,rows,blind=plan()
    m=json.loads(pinned(Path('Reports/six-ready-20261219/manifest.json'),manifest))
    proposal=json.loads(pinned(Path('Reports/six-sources-20261219/proposal.json'),
        'b0a49637f7bc9f41ae29cf7c77c6271f83b31589149841597348b601345aedca'))
    excluded={t['key']:t['reason'] for t in proposal['records'] if t['side']=='excluded'}
    require(len(excluded)==27 and len(hold)==14 and not hold.intersection(excluded),'exclusions')
    excluded.update(dict.fromkeys(hold,'license version pending'))
    records={t['key']:t for t in m['records']}
    require(len(records)==len(m['records'])==716 and not records.keys()&excluded.keys()
            and records.keys()|excluded.keys()==rows.keys() and len(rows)==757,'coverage')
    bug=comparisons()
    replay,inputs,results,errors={},{},{},{}
    for p in sorted(m['classes']):
        path=bug if p=='bugs' else Path('Reports')/(p+'-716-results-20261219')/'comparison.json'
        inputs[p]=digest(path)
        c=json.loads(path.read_bytes())['comparison']
        require(c['dev']==manifest and c['names']==m['classes'][p],'profile')
        router=c['runs']['candidate']['router']
        results[p]=router['classes']
        total={n:Counter() for n in c['names']}
        for stem,f in router['frames'].items():
            key=p+'/'+stem
            require(key in records and records[key]['side']=='valid' and rows[key]['image']==f['image'],key)
            v=score(c['names'],f['truth'],f['detections'])
            require(v==f['counts'],key)
            r=rows[key]
            for (n,b),(label,gt) in zip(f['truth'],r['gt'],strict=True):
                require(n==label and max(abs(x-y) for x,y in zip(b,gt,strict=True))<.000021,key)
            for n in v:total[n].update(v[n])
            replay[key]={'raw':f['detections']}
            if any(t['fp'] or t['fn'] for t in v.values()):errors[key]=v
        require(total==results[p],p)
    require(replay.keys()=={k for k,t in records.items() if t['side']=='valid'} and len(replay)==96,'validation')
    queue=[]
    for key,t in sorted(records.items()):
        r=rows[key]
        image=target/t['path']
        label=image.parent.parent/'labels'/(image.stem+'.txt')
        raw=pinned(label,m['files'][label.relative_to(target).as_posix()])
        verify(raw,r)
        require(digest(image)==r['image']==m['files'][t['path']] and r['image'] not in blind,key)
        item={k:r[k] for k in ('key','profile','source','size','gt','image')}
        item.update(url=image.as_uri(),role=t['side'],label=sha(raw),split=t['side'],flag=key in errors)
        if r.get('zoom'):item['zoom']=r['zoom']
        queue.append(item)
    head,old,tail=template(PAGE)
    pin=sha(canonical([manifest,inputs,old['pin']]))
    data=dict(pin=pin,rows=queue,membership={},notes={})
    head=head.replace('757 条 · 754 张','716 条 · 713 张').replace('757','716')
    head=head[:head.index('<option value="distance">')]+"""<option value="all">全部候选</option>
<option value="errors">路由差异</option><option value="pending">待复核</option>
<option value="train">训练侧</option><option value="valid">开发验证</option>
"""+head[head.index('<option value="fix">'):]
    head=head.replace('<option value="low">低门槛预测 · 0.05</option>','')
    tail=re.sub(r'const replay=.*',lambda _: 'const replay='+json.dumps(replay)+';',tail)
    tail=re.sub(r' list=data.rows.filter.*',""" list=data.rows.filter(r=>(!n||r.profile===n)&&(m==='all'||(m==='errors'&&r.flag)||m===r.role||(entries[r.key]?.decision||'pending')===m));""",tail)
    tail=tail[:tail.index(" if(r.role==='linked')")]+" el('decision').options[1].textContent='确认当前标注';\n"+tail[tail.index(' const [w,h]=r.size;'):]
    tail=tail.replace('six-review-distance-757.json','six-review-716.json').replace('旧版重点图需重新复核，可用迁移工具保留其他记录。','请使用本版导出的记录。')
    payload=(head+'const data='+json.dumps(data,ensure_ascii=False).replace('<','\\u003c')+tail).encode()
    save(page,payload)
    report=dict(manifest=manifest,pin=pin,page=sha(payload),comparisons=inputs,excluded=excluded,
        results=results,errors=errors,records=len(queue),unique=len({r['image'] for r in queue}),
        boxes=sum(len(r['gt']) for r in queue),independent_review_verified=False)
    save(out/'audit.json',canonical(report))
    print(len(errors),report['boxes'],report['unique'],report['page'])
    return data

if __name__=='__main__':
    data=build()
    print(intake(data,list(map(Path,sys.argv[1:]))))

