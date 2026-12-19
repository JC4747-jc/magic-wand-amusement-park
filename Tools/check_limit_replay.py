"""Compare response prefixes and retained GT indices on held photos. No inference."""
from review_linked import ROOT,Path,json,pinned,save,canonical,require
from score_six_boxes import score,iou
run='six-win-compare-limit-20261219-1'
out=Path('Reports')/run
before=json.loads(pinned(Path('Reports/six-win-compare-linked-20261219-1/comparison.json'),
    '8381b84e563689e6c390f3544f2886e699f3dbfdaf82b7ce39b302e64d4446a6'))
pin='160c42870352b12e1253d3fbfbbbc74a1d78e3a838ef4749a4093b1bbe0eec8a'
raw=pinned(out/'comparison.json' if (out/'comparison.json').exists() else ROOT/'artifacts'/run/'report.json',pin)
after=json.loads(raw)
g=json.loads((out/'resources.json').read_text(encoding='utf-8-sig'))
require(g['exitCode']==0 and not g['guardStop'] and g['runId']==run==after['run_id'],'guard')
require(g['runnerSha256']==after['runner'] and g['launcherSha256']=='98143d0c7c6571517b5630660cbf7a65f3cec84bc057ceb6aaa99759a2fce2d3','launcher')
require(after['cases']=={'cap16':[16,.399],'wide':[32,.1]} and not after['accepted_for_deployment'],'cases')
require(all(before[k]==after[k] for k in ('inputs','settings','policy','groups','page','torch','gpu','status')),'source change')
totals={}
details={}
for profile,n in [('room',6),('plant',3)]:
    for mode in ['baseline','candidate']:
        old=before['profiles'][profile][mode]
        cap,wide=[after['profiles'][profile][mode+'_'+tag] for tag in ['cap16','wide']]
        require(len(old)==len(cap)==len(wide)==n,profile)
        for a,b,c in zip(old,cap,wide):
            key=mode+'/'+a['key']
            require(all(a[k]==b[k]==c[k] for k in ('key','image','label','gt','weights','status','group')),key)
            require(a['pred']==b['pred'][:8] and b['pred']==[p for p in c['pred'] if p[1]>=.399][:16],key+' prefix')
            details[key]={}
            for tag,f in zip(['original','cap16','wide'],[a,b,c]):
                gt=f['gt']
                pred=f['pred']
                counts=score(a['counts'],gt,pred)
                require(counts==f['counts'],key)
                free=set(range(len(gt)))
                matches=[]
                for name,conf,box in sorted(pred,key=lambda p:-p[1]):
                    val,idx=max(((iou(box,gt[i][1]),i) for i in free if gt[i][0]==name),default=(0,None))
                    if val>=.5:
                        free.remove(idx)
                        matches.append(idx)
                    else:matches.append(None)
                t=[len(gt)-len(free),matches.count(None),len(free)]
                require(t==[sum(z[k] for z in counts.values()) for k in ('tp','fp','fn')],key)
                details[key][tag]=dict(tp_fp_fn=t,missed=sorted(free),matches=matches)
                group=profile+'/'+mode+'/'+tag
                totals[group]=[x+y for x,y in zip(totals.get(group,[0]*3),t)]
            if a['pred']!=b['pred']:print(key,details[key]['cap16'])
activity=details['candidate/room/927e3a1efe86960a']
require(all(v['missed']==[5,9] for v in activity.values()),'occluded chairs')
print(totals)
print(min(v['freeRAMGiB'] for v in g['samples']),max(v['ownedTreeRSSMiB'] for v in g['samples']))
save(out/'comparison.json',raw)
save(out/'audit.json',canonical(dict(source=pin,exact_prefix=True,totals=totals,details=details)))

