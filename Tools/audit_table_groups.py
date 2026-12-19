"""Verify 25 existing room validation frames against 33 supplemental probes."""
from table_pair import Path,json,pinned,require,root,canonical,save,sha
from label_tree_detail import base,match,fingerprint
from zipfile import ZipFile
from io import BytesIO

def groups():
    pins={'six-ready-20261219/manifest.json':'287c8aa77798cd06fea0233c560ed9235346205f5d7466e160918f691270c318',
          'dining-fit-20261219/comparison.json':'8649891190fcca335de13cd18826fe3bce0a2367286066f272d09aced7ba6354',
          'wood-20261219/supplement43.zip':'36f8c1e1b178448c0fea08b4025cd332d722ea4026e566f8dda82fc54703ffc7'}
    raw=[pinned(Path('Reports')/k,h) for k,h in pins.items()]
    manifest=json.loads(raw[0])
    frames=json.loads(raw[1])['room']['frames']
    with ZipFile(BytesIO(raw[2])) as z:doc=json.loads(z.read('index.json'))
    require(not doc['training_approved'] and not doc['independent_test'],'probe eligibility')
    valid=[]
    for t in manifest['records']:
        if not t['key'].startswith('room/') or t['side']!='valid':continue
        key=t['key'].split('/')[-1]
        h=manifest['files'][t['path']]
        require(frames[key]['image']==h,key)
        data=pinned(base/'six-candidate-dc27bb2691f4'/t['path'],h)
        valid.append(fingerprint(data,key,t['group'],'valid'))
    probes=[fingerprint(pinned(root/r['local'],r['image']),r['key'],r['key'],'probe')
            for r in doc['records'] if r['profile']=='room']
    require(len(valid)==len(frames)==25 and len(probes)==33,'sets')
    require(len({t['sha'] for t in valid+probes})==58,'exact')
    for a in valid:
        for b in probes:
            require(a['key']!=b['key'] and a['group'].split('/')[-1]!=b['group'] and not match(a,b),(a['key'],b['key']))
    return dict(inputs=pins,pairs=len(valid)*len(probes),training_approved=False,
                groups=[{k:t[k] for k in ('key','group','split','sha')} for t in valid+probes])
if __name__=='__main__':
    data=canonical(groups())
    save(Path('Reports/table-pair-20261219/groups.json'),data)
    print(sha(data))
