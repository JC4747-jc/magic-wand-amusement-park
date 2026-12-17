"""Cross-check the local review queue and the exact development candidate."""
from assemble_six_r2 import *


PAGE=ROOT/'six-review-654-room.html'
EXTRA={'statue/ceramic-65904514','bugs/inat-photo-747009561','tree/f135a27fc2b4ae83','tree/geo-3091048'}

def check(z,rows):
    keys={k.split('/')[0]+'/'+Path(k).stem:k for k in z.namelist() if '/images/' in k}
    require(len(keys)==650 and len(rows)==654,'size')
    require(set(rows)==set(keys)|EXTRA and not set(keys)&EXTRA,'queue')
    splits=Counter()
    for key,k in keys.items():
        r=rows[key]
        profile,split=k.split('/')[:2]
        require(r['profile']==profile and r['key']==key,key)
        require(r['split']==split or (r['split']=='candidate' and split=='train'),key)
        splits[split,r['split']]+=1
        b=z.read(lab(k))
        require(sha(b)==r['label'] and sha(z.read(k))==r['image'],key)
        gt=[[c,list(map(round,box))] for c,box in r['gt']]
        require(parse(b,CLASSES[profile],r['size'])==gt,key)
    return splits

def main():
    require(digest(DST)=='50396e610b11a5aa6faeac3f51e99eecffe7ec4acc645d3128776f836a15d6be','candidate')
    require(digest(REPORT)=='a3aca8b174dba750a86f3796c562709aaf97027292e67f3d062031b570d4a1bb','report')
    require(digest(PAGE)=='6075d3ae242bf5504eab2d4d7f512171dab8983751969fdb5cd92f2ed3e674c4','page')
    data=json.JSONDecoder().raw_decode(PAGE.read_text(encoding='utf8').split('const data=',1)[1])[0]
    rows={r['key']:r for r in data['rows']}
    require(len(data['rows'])==len(rows),'duplicates')
    with ZipFile(DST) as z:
        print(check(z,rows))
        for key,field,value in [
            ('plant/interior-17573895','gt',[]),
            ('plant/interior-48371293','image','0'*64),
            ('room/2b2c4fe6d63a13e4','label','0'*64),
            ('room/commons-28289869','split','valid'),
            ('plant/commons-58925193','split','train')]:
            bad=dict(rows)
            bad[key]=dict(rows[key],**{field:value})
            try:check(z,bad)
            except ValueError as e:
                require(str(e)==key,'unrelated error')
            else:raise ValueError('invalid row accepted '+key)
    print('5 mutations rejected')
if __name__=='__main__':main()
