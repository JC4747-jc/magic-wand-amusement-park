"""Regression checks for candidate-only source evidence."""
from six_sources import load,lookup,check,template,PAGE,require,Path,json,out,holds
from copy import deepcopy

def test():
    p=load('Reports/six-split-20261219/proposal.json')
    after=json.loads((out/'proposal.json').read_bytes())
    require(not p['approved'] and not after['approved'],'approval')
    old={t['key']:t for t in p['records']}
    current={t['key']:t for t in after['records']}
    require(set(old)==set(current) and {k for k in old if old[k]!=current[k]}==set(holds),'scope')
    require(all(current[k]['side']=='excluded' and current[k]['member'] is None for k in holds),'hold')
    src=lookup({t['image'] for t in old.values() if t['reason']=='new proposal'})
    rows={r['key']:r for r in template(PAGE)[1]['rows']}
    key='bugs/inat-photo-728420970'
    r=rows[key]
    s,path,status=src[r['image']]
    require(check(r,s,path,status)['sourceStatus'].startswith('candidate'),'positive')
    for field,value in [('author',' '),('license','https://creativecommonsXorg/publicdomain/zero/1.0/'),
                        ('frame','a'*64),('sha256','0'*64),('content',[220,0,500,480]),
                        ('annotation','f'*64),('gt',[['Spider',[210,35,473,323]]])]:
        row,source=deepcopy(r),deepcopy(s)
        if field in ('gt','annotation'):row[field]=value
        else:source[field]=value
        try:check(row,source,path,status)
        except ValueError:continue
        raise AssertionError(field)
    print('two exclusions only, candidate restoration and seven negative cases passed')
if __name__=='__main__':test()
