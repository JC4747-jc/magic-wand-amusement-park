"""Export a class-level capture checklist. Only read session and queue metadata."""
from picf_inventory import project,reports,check,read,sha,queues,json
from collections import Counter
import csv,io

out=reports/'picf794-20261219'
def load(path,pin):
    raw=read(path,2*1024**2)
    check(sha(raw)==pin,str(path))
    return json.loads(raw)
def save(path,data):
    if path.exists():check(path.read_bytes()==data,'snapshot changed, use a new report')
    else:
        with path.open('xb') as f:f.write(data)

def main():
    scan=load(out/'scan.json','ced1b1c903fd70e1422670eb2325c18e5a30778f87cb37976df5b8843a27ba18')
    prior=load(reports/'picf725-20261219/scan.json','283b716c91db4a6c9a5d6f4213c9201156d4d16860b27aac049d2589b06de80b')
    check(scan['review_pairs']==prior['review_pairs'],'new similarities require review')
    sessions=[]
    for f in sorted((project/'.codex-tmp/device-capture').glob('*/session.json')):
        raw=read(f,2*1024**2)
        d=json.loads(raw)
        check(d['session_id']==f.parent.name and d['declared_source']=='editor_synthetic'
              and not d['device_domain_verified'],'new session requires source review')
        sessions.append(dict(id=d['session_id'],scene=d['scene'],source=d['declared_source'],
                             frames=len(d['records']),sha256=sha(raw)))
    check(len(sessions)==4,'check session inventory')
    queue_sizes={k:len(load(reports/k/'queue.json',v)['mapping']) for k,v in queues.items()}
    check(sum(queue_sizes.values())==110,'queue size')
    data=io.StringIO()
    writer=csv.writer(data)
    writer.writerow(['profile','class','train_positive_images','train_boxes','valid_positive_images','valid_boxes',
                     'supplement_positive_images','supplement_boxes','verified_capture_frames'])
    sums=Counter()
    for p,v in sorted(scan['coverage']['profiles'].items()):
        for name in sorted(v['train']['classes']):
            row=[p,name]
            for side in ['train','valid','supplement']:
                t=v.get(side,{})
                count=t.get('classes',{}).get(name,0)
                n=t.get('positive_images',{}).get(name,0)
                check(0<=n<=count,name)
                row.extend([n,count])
                sums[side]+=count
            writer.writerow(row+[0])
    check(sums==dict(train=810,valid=135,supplement=101),'box totals')
    save(out/'coverage.csv',data.getvalue().encode())
    save(out/'sessions.json',(json.dumps(dict(sessions=sessions,queue_sizes=queue_sizes,boxes=sums),
        indent=2,sort_keys=True)+'\n').encode())

if __name__=='__main__':main()

