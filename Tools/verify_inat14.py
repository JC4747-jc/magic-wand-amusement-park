"""Offline photo-level comparison. Source mapping is inferred, not a rights clearance."""
from materialize_six_candidates import (plan, pins, reserve, Path, json, pinned, sha, save,
    canonical, require, ZipFile, BytesIO, verify, urlsplit, url2pathname)
from collections import Counter

cache = Path('.codex-tmp/inat14')
out = Path('Reports/inat14-20261219')
revision = 'ac620762f0ab0466d1348fa12a9f6ff86013fdd4'
sources = {
    'batch':'a30475ff5fcf86f76ae9446fabd511c48ea5b7dc1ba6c7e260987423a438bfd7',
    'photo':'b24436fbe0a318ddb35aba690f64737cf60b8ebbc8570dd5f658525b94441d2b',
    'license_module':'4f13be6e7aaf8f93d910b764463ce42449abccea21de9a6535e606a60f964965'}
history = 'TrainingData/bugs-inat-context-comparison-split-20261122.json'
history_pin = 'd063ae8c9ce9da0c02f0c8fddc7fa1e35c8832a89c67d93cd4392de46a7650e8'

def compare(t, old, obs):
    key = t['key']
    oid = int(key.split('-')[-1])
    pid = int(t['photoPage'].split('/')[-1])
    require(obs['id']==oid and t['page']==old['source_page']==f'https://www.inaturalist.org/observations/{oid}', key)
    require(t['photoPage']==f'https://www.inaturalist.org/photos/{pid}', key)
    matches = [p for p in obs['photos'] if p['id']==pid]
    require(len(matches)==1, key)
    p = matches[0]
    require(p['hidden'] is False and p['flags']==[] and p['moderator_actions']==[],key)
    base = f'https://inaturalist-open-data.s3.amazonaws.com/photos/{pid}/'
    require(p['url']==base+'square.jpg' and old.get('image_url',old.get('download_url'))==base+'large.jpg',key)
    code = p['license_code']
    require(code in ('cc-by','cc-by-sa') and code==old['license']==t['license'],key)
    require(p['attribution']==old['author']==t['author'] and t['author'],key)
    require(old['key']==key[5:] and t['file']==history and old['sha256']==t['original'],key)
    require(old['split']==t['side']=='train' and t['boxes']==1,key)
    return dict(key=key, group=t['group'], photo=pid, observation=oid, author=t['author'],
                apiCode=code, inferredURL=f'https://creativecommons.org/licenses/{code[3:]}/4.0/',
                original=t['original'], image=t['image'], label=t['label'], member=t['member'])

def main():
    reserve()
    raw = {n:pinned(cache/n,h) for n,h in sources.items()}
    require(b'include Shared::LicenseModule' in raw['photo'],'photo model')
    module = raw['license_module'].decode()
    require('CC_VERSION = "4.0"' in module and 'def license_url_for_code' in module,'version')
    for code in ['by','by-sa']:
        token = 'Observation::CC_'+code.upper().replace('-','_')+','
        require(any(token in line and '/licenses/'+code+'/#{CC_VERSION}/' in line
                    for line in module.splitlines()),code)
    batch = json.loads(raw['batch'])
    obs = {o['id']:o for o in batch['results']}
    credits,pending,rows,blind = plan()
    require(len(obs)==len(batch['results'])==batch['total_results']==len(pending),'batch')
    original = json.loads(pinned(Path(history),history_pin))['records']
    results = []
    with ZipFile(BytesIO(pinned(Path('Reports/six-sources-20261219/candidate-labels.zip'),pins['labels']))) as z:
        for t in credits:
            k = t['key']
            if k not in pending:
                continue
            old = original[t['row']]
            result = compare(t,old,obs[int(k.split('-')[-1])])
            pinned(Path(old['source_path']),t['original'])
            r = rows[k]
            u = urlsplit(r['url'])
            require(u.scheme=='file' and not u.netloc and r['image']==t['image'],k)
            pinned(Path(url2pathname(u.path)),t['image'])
            require(not {t['original'],t['image']}&blind and [c for c,_ in r['gt']]==['Cockroach'],k)
            label = z.read(t['member'])
            require(sha(label)==t['label'],k)
            verify(label,r)
            results.append(result)
    require(len({r['photo'] for r in results})==14 and len({r['group'] for r in results})==13,'groups')
    url = 'https://api.inaturalist.org/v1/observations/'+','.join(str(r['observation']) for r in results)
    doc = dict(approved=False,addedToTraining=False,versionSource='upstream source mapping only',
               upstream=revision, api=url, inputs=sources, history=history_pin, pins=pins,
               counts=Counter(r['apiCode'] for r in results), records=results)
    save(out/'binding.json',canonical(doc))
    print(doc['counts'],sha(canonical(doc)))

if __name__=='__main__':
    main()
