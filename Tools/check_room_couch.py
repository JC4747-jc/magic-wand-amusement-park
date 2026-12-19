"""Cross-check stored archive, source identity and split accounting."""
from collect_room_couch import out,dest,sha,json,require,pinned,aliases,canonical,save
from zipfile import ZipFile
from collections import Counter
import math
src=json.loads(pinned(dest/'intake.json','7da00298592a4312d4144d8427f8de63ff92b51c242c5c265ded6cebd03f9baa'))
doc=json.loads((out/'binding.json').read_bytes())
require(doc['approved'] is False and doc['sourcePins']==src['pins'],'status')
pinned(dest/'boxes.jpg',doc['sheet'])
archive=out/'labels.zip'
pinned(archive,doc['labels'])
seen=set()
members=[]
counts=Counter()
with ZipFile(archive) as z:
    require(z.testzip() is None,'CRC')
    for r,s in zip(doc['records'],src['records'],strict=True):
        require(r['image']==s['sha256'] and s['distance']>7,'image')
        tokens=aliases([s['page'],s['author'],s['account'].rstrip('/').split('/')[-1]])
        require(tokens and not seen&tokens,'group')
        seen.update(tokens)
        if r['status']=='hold':
            require('targets' not in r,'hold')
            continue
        require(r['source']==s and r['status']=='candidate','source')
        w,h=s['size']
        pinned(dest/(s['key']+'.jpg'),r['image'])
        for profile,t in r['targets'].items():
            member=profile+'/labels/'+s['key']+'.txt'
            members.append(member)
            b=z.read(member)
            require(b and sha(b)==t['label'] and member==t['member'],member)
            for line,(name,box) in zip(b.splitlines(),t['gt'],strict=True):
                c,*coords=line.split()
                require(c=={'room':{'chair':b'0','couch':b'1'},'plant':{'PottedPlant':b'0'}}[profile][name],member)
                u,v,a,d=map(float,coords)
                edges=[(u-a/2)*w,(v-d/2)*h,(u+a/2)*w,(v+d/2)*h]
                require(a>0 and d>0 and all(math.isclose(x,y,abs_tol=.00001) for x,y in zip(edges,box,strict=True)),member)
                counts[name]+=1
    require(sorted(members)==sorted(z.namelist()) and len(members)==5,'inventory')
require(counts==dict(chair=1,couch=5,PottedPlant=2),'counts')
coverage=json.loads((out/'coverage.json').read_bytes())
totals=Counter()
for splits in coverage['profiles'].values():
    for k,v in splits.items():totals[k]+=v['frames']
require(sum(totals.values())==701,'scope')
groups=json.loads((out/'groups.json').read_bytes())
require(not groups['trainValidHits'],'shared sources')
save(out/'checks.json',canonical(dict(counts=counts,oldSplits=totals,photos=4,held=6,
    approved=False,files={p:sha((out/p).read_bytes()) for p in ['coverage.json','groups.json','labels.zip','binding.json']})))
print(totals,counts)
