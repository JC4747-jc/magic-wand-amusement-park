"""Check exported decisions against the pinned local queue. Never edits labels."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import url2pathname

PAGE = Path('.codex-tmp/yolo-training/six-review-644.html')
DIGEST = '2b9bbcb570dd562ee2a23661f6e8d5d5f98e7e5e95f365eba03cff722127191b'
CHOICES = ('fix', 'unsure', '', 'ok')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), 'duplicate JSON key')
    return result


def queue():
    raw = PAGE.read_bytes()
    require(sha256(raw).hexdigest() == DIGEST, 'review page changed')
    data = json.JSONDecoder().raw_decode(raw.decode().split('const data=', 1)[1])[0]
    for r in data['rows']:
        path = Path(url2pathname(urlsplit(r['url']).path))
        require(sha256(path.read_bytes()).hexdigest() == r['image'], 'image changed '+r['key'])
    return data


def intake(data, files):
    rows = {r['key']: r for r in data['rows']}
    entries, sources = {}, []
    for path in files:
        with path.open('rb') as stream:
            raw = stream.read(8000001)
        require(len(raw) <= 8000000, 'oversized receipt')
        doc = json.loads(raw.decode('utf-8-sig'), object_pairs_hook=unique)
        require(isinstance(doc, dict) and set(doc) == {'pin','entries'}
                and doc['pin'] in (data['pin'], data['previous'])
                and isinstance(doc['entries'], dict), 'unexpected receipt or version')
        sources.append(sha256(raw).hexdigest())
        for key, item in doc['entries'].items():
            require(key in rows, 'unknown row')
            r = rows[key]
            require(doc['pin'] == data['pin'] or r.get('batch') != 'confusers', 'future row')
            require(isinstance(item, dict) and set(item) == {'image','label','decision','note'}
                    and item['image'] == r['image'] and item['label'] == r['label']
                    and item['decision'] in CHOICES and isinstance(item['note'], str), 'invalid '+key)
            item['note'].encode('utf8')
            require(entries.get(key, item) == item, 'conflict '+key)
            entries[key] = item
    counts = Counter()
    pending = []
    for key, row in rows.items():
        status = entries.get(key, {}).get('decision', '') or 'missing'
        counts[status] += 1
        if status != 'ok':
            pending.append(dict(key=key, status=status, split=row['split'],
                                flagged=bool(data['notes'].get(key, {}).get('check'))))
    pending.sort(key=lambda x: (['fix','unsure','missing'].index(x['status']),
                                x['key'] != 'tree/commons-34656434', not x['flagged']))
    return dict(pin=data['pin'], page_sha256=DIGEST, receipts=sources,
                independent_review_verified=False, counts=dict(counts), pending=pending)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('receipts', nargs='*', type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    report = intake(queue(), args.receipts)
    with args.out.open('x', encoding='utf8') as dest:
        json.dump(report, dest, ensure_ascii=False, indent=2)
    print(report['counts'], 'Reviewer independence not verified.')
