"""Reject prior exposure and report missing coverage. No test data decoding."""
from audit_review_sources import audit,OUT,canonical,save,digest,Path,json,require,Counter

LOCK=Path('Reports/six-test-lock-20261218/test.json')

def inventory(data,lock):
    require(data['pins'][LOCK.as_posix()]==digest(LOCK),'test metadata drift')
    excluded=set(data['exclude_from_blind'])
    remaining=set(data['unverified_remainder'])
    rows={x['profile']+'/'+x['id']:x for x in lock['records']}
    require(len(rows)==len(lock['records'])==90 and not remaining&excluded and
            remaining|excluded==set(rows),'membership')
    require(set(data['exposed'])<=excluded,'viewed photo readmitted')
    for issue in data['conflicts']:
        require(not remaining.intersection(issue['keys']),'source collision')
    def summary(keys):
        result={}
        for profile in sorted(lock['names']):
            samples=[rows[k] for k in sorted(keys) if rows[k]['profile']==profile]
            boxes=Counter(c for r in samples for c in r['classes'])
            require(set(boxes)<=set(lock['names'][profile]),profile)
            result[profile]=dict(images=len(samples),backgrounds=sum(not x['classes'] for x in samples),
                boxes={n:boxes[n] for n in lock['names'][profile]},
                images_per_class={n:sum(n in r['classes'] for r in samples) for n in lock['names'][profile]})
        return result
    return dict(approved_for_blind_evaluation=False,
        scope='Inventory only. Replacement reference matches historical counts and is not an acceptance criterion.',
        replacement_reference=summary(excluded),remaining_unverified=summary(remaining),
        excluded_sha256=sorted({rows[k][f] for k in excluded for f in ['image_sha256','source_sha256'] if rows[k].get(f)}))

if __name__=='__main__':
    data=audit()
    require((OUT/'audit.json').read_bytes()==canonical(data),'audit drift')
    lock=json.loads(LOCK.read_bytes())
    result=inventory(data,lock)
    rejected=[]
    x=data['exposed'][0]
    for name,change in [
         ('overlap',dict(unverified_remainder=data['unverified_remainder']+[x])),
         ('missing',dict(exclude_from_blind=data['exclude_from_blind'][1:])),
         ('readmit',dict(exclude_from_blind=[k for k in data['exclude_from_blind'] if k!=x],
                         unverified_remainder=data['unverified_remainder']+[x])),
         ('collision',dict(conflicts=[dict(keys=data['unverified_remainder'][:1])])),
         ('drift',dict(pins={LOCK.as_posix():'wrong'}))]:
        try:inventory(dict(data,**change),lock)
        except ValueError:rejected.append(name)
        else:raise AssertionError(name)
    result.update(audit_sha=digest(OUT/'audit.json'),rejected=rejected)
    save(OUT/'inventory.json',canonical(result))
    print(rejected)
    for k,v in result['replacement_reference'].items():
        if v['images']:print(k,v)

