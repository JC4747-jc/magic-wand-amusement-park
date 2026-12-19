"""Check held indoor annotations and create a separate local queue."""
from indoor_hard import root,out,Path,json,pinned,sha,save,canonical,require,pool
from materialize_six_candidates import verify,template
from review_distance import intake
from zipfile import ZipFile
from io import BytesIO
import re,sys
base=root/'six-review-716.html'
page=root/'indoor-hard-review.html'
pin='1ca2c23716444edbf6d171f2d42871ae8e73fd9292bb1348776550f0527baf07'
def build():
    doc=json.loads(pinned(out/'binding.json',pin))
    pinned(base,'b42b3e8eab3635a236625acfcb7cfff0784ecce6d58689b52723385754a1e921')
    head,old,tail=template(base)
    rows=[]
    notes={}
    inputs={}
    candidates={x['id']:x for x in pool()[0]}
    with ZipFile(BytesIO(pinned(out/'labels.zip',doc['labels']))) as z:
        for r in doc['records']:
            s=r['source']
            require(s==candidates[s['id']] and r['distance']>7 and r['status']=='held',r['group'])
            inputs[s['metadata']]=sha((root/(s['metadata']+'.json')).read_bytes())
            image=Path(s['path']).resolve()
            pinned(image,s['sha256'])
            for p,t in r['targets'].items():
                k=p+'/'+r['group']
                row=dict(key=k,profile=p,role='held',split='held',source=s['author'],image=s['sha256'],
                         label=t['label'],gt=t['gt'],size=s['size'],url=image.as_uri())
                raw=z.read(t['member'])
                require(sha(raw)==t['label'] and t['member']==p+'/labels/'+r['group']+'.txt',k)
                verify(raw,row)
                rows.append(row)
                notes[k]={'text':r['note']}
        require(len(z.namelist())==len({r['key'] for r in rows})==len(rows)==9,'membership')
    require(len({r['image'] for r in rows})==8 and sum(len(r['gt']) for r in rows)==49,'size')
    require(not {r['image'] for r in rows}&{r['image'] for r in old['rows']},'overlap')
    data=dict(pin=pin,rows=rows,notes=notes,membership={})
    head=head.replace('716 条 · 713 张','室内增量 · 9 条 · 8 张').replace(' · 716',' · 室内增量')
    head=re.sub('<option value="(?:train|valid|errors)">.*?</option>','',head)
    tail=re.sub(r'const replay=.*','const replay={};',tail)
    tail=re.sub(r'const titles=.*',"const titles={room:'家具',plant:'盆栽'};",tail)
    tail=re.sub(r'const scope=.*',"const scope={held:'待复核 · 未入训练'};",tail)
    tail=tail.replace('six-review-716.json','indoor-hard-review.json')
    raw=(head+'const data='+json.dumps(data,ensure_ascii=False).replace('<','\\u003c')+tail).encode()
    save(page,raw)
    save(out/'checks.json',canonical(dict(inputs=inputs,pin=pin,page=sha(raw),approved=False,
         base=old['pin'],images=8,labels=9,boxes=49,minimumDistance=min(t['distance'] for t in doc['records']))))
    return data
if __name__=='__main__':print(intake(build(),list(map(Path,sys.argv[1:]))))
