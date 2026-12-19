from materialize_six_candidates import plan, guard, pinned, require, Path, json, sha, canonical, save, url2pathname, urlsplit
from collect_room_couch import aliases, signature
from PIL import Image, ImageDraw
from io import BytesIO
root=Path('.codex-tmp/yolo-training')
out=Path('Reports/indoor-hard-20261219')
def pool():
    guard()
    credits,pending,rows,blind=plan()
    seen=set()
    for f in ['six-test-lock-20261218/test','six-active-20261218/index','six-blind-queue-20261218/reserve']:
        for r in json.loads(Path('Reports/'+f+'.json').read_bytes())['records']:
            seen.update(aliases([r.get(k) for k in ['author','page','image_sha256','sha256','source_page']]+r.get('aliases',[])))
            seen.add('id:'+r.get('id',r.get('key','')).split('/')[-1])
    for t in credits:seen.update(aliases([t['image'],t['original'],t['author'],t['page']]))
    for k,r in rows.items():
        seen.update(aliases([r['image'],r['source']]))
        seen.add('id:'+k.split('/')[-1])
    for h in blind:seen.add('sha:'+h)
    found={}
    for name in ['room-dine-20261218/commons','room-home-20261218/dining','room-home-20261218/commons','room-places-20261217/commons','room-places-20261217/more-commons','room-context-20261217/commons','plant-extra-20261217/commons','plant-vase-20261217/commons','plant-near-20261217/commons']:
        file=root/(name+'.json')
        for r in json.loads(file.read_bytes())['records']:
            if not r.get('author') or 'creativecommons.org/' not in r.get('license',''):continue
            tags=aliases([r['author'],r['source_page'],r['sha256']])|{'id:commons-'+str(r['id'])}
            if tags&seen:continue
            found[r['id']]=dict(r,metadata=name)
    return list(found.values()),rows

if __name__=='__main__':
    candidates,_=pool()
    print(len(candidates))
    for i in range(0,len(candidates),24):
        sheet=Image.new('RGB',(840,840))
        for j,r in enumerate(candidates[i:i+24]):
            im=Image.open(BytesIO(pinned(Path(r['path']),r['sha256']))).convert('RGB')
            im.thumbnail((208,117))
            x,y=j%4*210,j//4*140
            sheet.paste(im,(x,y))
            ImageDraw.Draw(sheet).text((x,y+117),str(i+j)+' '+str(r['id']))
        sheet.save(root/('indoor-pool-'+str(i)+'.jpg'),quality=87)

