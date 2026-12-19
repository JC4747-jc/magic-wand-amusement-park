"""Audit expanded development loader output without opening any test photos."""
from chair_review import ROOT,report,root,json,require,canonical,save,pinned,sha,Counter
from collections import defaultdict
import sys

def audit(run):
    require(run.startswith('six-win-val-expanded-') and run.replace('-','').isalnum(),'run id')
    result=(root/'artifacts'/run/'report.json').read_bytes()
    loader=json.loads(result)
    resource=json.loads((ROOT/'Reports'/run/'resources.json').read_text(encoding='utf-8-sig'))
    require(resource['exitCode']==0 and not resource['guardStop'] and loader['run']==resource['runId']==run,'run')
    require(loader['status']=='DATASET_READ_ONLY_CHECKED' and not loader['training_started'],'scope')
    require(loader['runner']==resource['runnerSha256']==sha((ROOT/'Tools/load_six_candidates.py').read_bytes()),'worker')
    require(resource['launcherSha256']==sha((ROOT/'Tools/validate_six_bounded.ps1').read_bytes()),'launcher')
    def read(name,pin):
        return json.loads(pinned(ROOT/'Reports'/(name+'-20261219')/'manifest.json',pin))
    base=read('six-ready',loader['manifest'])
    indoor=read('indoor-fit',loader['extraManifest'])
    dining=read('dining-fit',loader['roomManifests']['dining-fit'])
    chair=read('chair-review',loader['roomManifests']['chair-review'])
    require(chair['profiles']==loader['profiles'] and chair['configs']==loader['configs'],'output')
    sides=defaultdict(set)
    count=Counter()
    images=defaultdict(list)
    def add(key,group,image,side):
        for token in ('key:'+key.split('/')[-1],'group:'+group.split('/')[-1],'image:'+image):
            sides[token].add(side)
        images[image].append(key)
        count[side]+=1
    for t in base['records']:add(t['key'],t['group'],base['files'][t['path']],t['side'])
    for t in indoor['groups']:
        for p in t['profiles']:add(p+'/'+t['group'],t['group'],t['image'],'train')
    for layer in [dining,chair]:
        for path,image in layer['files'].items():
            if path.startswith('images/'):
                key=path.split('/')[1].split('.')[0]
                add('room/'+key,key,image,'train')
    conflicts=[t for t,v in sides.items() if len(v)!=1]
    require(not conflicts,conflicts)
    require(count=={'train':635,'valid':96},count)
    boxes={k:sum(sum(p[k]['classes'].values()) for p in loader['profiles'].values()) for k in count}
    reused={k:v for k,v in images.items() if len(v)>1}
    require(all(len(v)==len(set(v)) for v in images.values()),'duplicate profile record')
    doc=dict(count=count,boxes=boxes,unique_images=len(images),reused=reused,conflicts=conflicts,
             loader=sha(result),minFreeGiB=min(x['freeRAMGiB'] for x in resource['samples']),
             maxTreeMiB=max(x['ownedTreeRSSMiB'] for x in resource['samples']))
    save(report/'loader.json',result)
    save(report/'split.json',canonical(doc))
    print(count,boxes,len(images),len(reused),doc['minFreeGiB'],doc['maxTreeMiB'])
if __name__=='__main__':audit(sys.argv[1])
