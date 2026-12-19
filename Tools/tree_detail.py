"""Development-only candidates from cached solitary tree category records."""
from field_three import sources,root,Path,json,pinned,require,sys
from sofa_field import sources as prior,collect_batch
from label_sofa_field import tags,scan,history

dest=root/'tree-detail-20261219'
ids=[183153948,178297200,55446788,93659342,80043303,15333899,8822830,78674527,52334821,81444844,59949377,48391767]

def collect(fetch=False):
    found=sources()[0]
    _,seen,skip=prior(True)
    _,existing,blind=scan()
    history(existing)
    seen.update(existing)
    for name,pin in [('chair-back','bcc6ff137a8614a0db21974c331a3b0ff056df11ddbb6122aa1b63f9e4b1e669'),
                     ('dining-perspective','3520883efcf4b5f60e4535bef11021c3e2482a3fb2972c64cab7c7924d19eee9')]:
        for t in json.loads(pinned(Path('Reports')/(name+'-20261219')/'binding.json',pin))['records']:
            seen.update(tags(t['source']))
    for i in ids:
        s=found[i]
        keys=tags(s)
        require(s['profile']=='tree' and s['category'].startswith('Solitary trees') and not keys&seen,i)
        seen.update(keys)
    return collect_batch(dest,ids,(found,seen,skip|blind),fetch)

if __name__=='__main__':collect(sys.argv[1:]==['--fetch'])
