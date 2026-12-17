"""Verify the local candidate against frozen field splits and exact legacy IDs."""
import json
from pathlib import Path
from zipfile import ZipFile

from merge_field_training_20261217 import BASE, FIELD, PROFILES, digest, materialize, require


def check():
    path = BASE / 'field-legacy-20261217.zip'
    rebuilt = materialize()
    with ZipFile(path) as z, ZipFile(FIELD) as field:
        require(z.namelist() == sorted(rebuilt) and z.testzip() is None, 'contents')
        require(all(z.read(n) == v for n, v in rebuilt.items()), 'reproduction')
        raw = z.read('index.json')
        require(digest(raw) == 'd897832c8a8432188c1ba187665ae9fe0627dfc52cd25fb0c1c1e73a7fffb30d', 'index')
        index = json.loads(raw)
        old = {}
        for p, name in [('tree','tree-profile-split-v1'), ('statue','statue-profile-split-v4'),
                        ('bugs','bugs-house-context-20261123')]:
            data = json.loads(Path('TrainingData', name+'.json').read_bytes())
            for r in data.get('existing_pairs', []) + data['records']:
                old[p,r.get('key') or r['image_id']] = r['split']
        held = {(r['profile'], r['id']): r['split'] for r in index['legacy_not_exported']}
        require(held == {k:v for k,v in old.items() if v != 'train'}, 'legacy holdouts')
        require(len(held) == 39 and len(old) == 260, 'old counts')
        train = set()
        seen = set()
        for row in index['records']:
            key = row['profile'], row['id']
            require(key not in seen and key not in held, key)
            seen.add(key)
            if row['cohort'] == 'legacy':
                require(row['split'] == old[key] == 'train', key)
                train.add(key)
            for item in ('image','label'):
                name = row[item]
                require(digest(z.read(name)) == row[item+'_sha256'], name)
                if row['cohort'] == 'field':
                    require(field.read(name) == z.read(name), name)
        require(train == set(old)-set(held), 'missing train')
        for p in PROFILES:
            for split in ('valid','test'):
                prefix = p+'/'+split+'/'
                require({n for n in z.namelist() if n.startswith(prefix)} ==
                        {n for n in field.namelist() if n.startswith(prefix)}, prefix)
        require(len(seen) == 328 and len(train) == 221, 'counts')
        print(len(z.namelist()), digest(raw), digest(path.read_bytes()))


if __name__ == '__main__':
    check()

