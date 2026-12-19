"""Count positive images and declared source groups, not just boxes."""
from chair_review import report, target, indoor, dining, extra, json, pinned, save, canonical, Counter
from collections import defaultdict

def build():
    loader=json.loads(pinned(report/'loader.json','c92213903fd2247511ccb5e85608d9a3b0f75b6e471ae826dc51e5c453a2e7ab'))
    pins={'six-ready':loader['manifest'],'indoor-fit':loader['extraManifest'],**loader['roomManifests']}
    manifests={k:json.loads(pinned(report.parent/(k+'-20261219')/'manifest.json',v)) for k,v in pins.items()}
    m=manifests['six-ready']
    rows=[(target,t['path'],t['side'],t['group'].split('/')[-1]) for t in m['records']]
    for t in manifests['indoor-fit']['groups']:
        for p in t['profiles']:rows.append((indoor,p+'/images/'+t['group']+'.jpg','train',t['group']))
    for folder,name in [(dining,'dining-fit'),(extra,'chair-review')]:
        for path in manifests[name]['files']:
            if path.startswith('images/'):rows.append((folder,path,'train',path[7:-4]))
    sources={target:'six-ready',indoor:'indoor-fit',dining:'dining-fit',extra:'chair-review'}
    files={folder:manifests[name]['files'] for folder,name in sources.items()}
    counts=defaultdict(Counter)
    groups=defaultdict(set)
    photos=defaultdict(set)
    totals=Counter()
    empty=Counter()
    for folder,path,side,group in rows:
        p='room' if folder in (dining,extra) else path.split('/')[0]
        key=(p,side)
        totals[key]+=1
        label=path.replace('images/','labels/').rsplit('.',1)[0]+'.txt'
        lines=pinned(folder/label,files[folder][label]).splitlines()
        if not lines:empty[key]+=1
        for line in lines:
            cls=m['classes'][p][int(line.split()[0])]
            counts[key][cls]+=1
            groups[p,side,cls].add(group)
            photos[p,side,cls].add(files[folder][path])
    result={}
    for p,data in loader['profiles'].items():
        for side,stats in data.items():
            key=(p,side)
            if dict(counts[key])!=stats['classes'] or totals[key]!=stats['images'] or empty[key]!=stats['empty']:
                raise ValueError(key)
            for cls,n in counts[key].items():
                g=groups[p,side,cls]
                result.setdefault(p+'/'+cls,{})[side]=dict(boxes=n,photos=len(photos[p,side,cls]),groups=len(g))
    save(report/'coverage.json',canonical(dict(inputs=pins,classes=result)))
    for name,d in sorted(result.items(),key=lambda x:x[1]['valid']['groups']):
        print(name,*(list(d[k].values()) for k in ['train','valid']))
if __name__=='__main__':build()
