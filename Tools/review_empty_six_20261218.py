"""Render local contact sheets for review of empty labels, six-profile baseline only."""
import hashlib, json, io
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
from PIL import Image, ImageDraw
from lock_six_test_20261218 import BASE, PIN, LOCK, check, sha

def main():
    with BASE.open('rb') as f:
        check(hashlib.file_digest(f,'sha256').hexdigest()==PIN,'archive')
    check(sha(LOCK.read_bytes())=='69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a','test lock')
    locked = {r['id'] for r in json.loads(LOCK.read_bytes())['records'] if not r['classes']}
    out=Path('.codex-tmp/empty-review-20261218')
    out.mkdir(exist_ok=True)
    with ZipFile(BASE) as z:
        batch=[]
        for r in json.loads(z.read('index.json'))['records']:
            label=z.read(r['label'])
            check(sha(label)==r['label_sha256'] and len(label.splitlines())==len(r['classes']),r['id'])
            if not r['classes']:
                check(not label.strip(),r['id'])
                batch.append(r)
        batch.sort(key=lambda r:(r['profile'],r['id']))
        check(len(batch)==111 and {r['id'] for r in batch if r['split']=='test'}==locked,'population')
        for i,r in enumerate(batch):
            if not i%24:
                sheet=Image.new('RGB',(1080,1104),'#182635')
                draw=ImageDraw.Draw(sheet)
            raw=z.read(r['image'])
            check(sha(raw)==r['image_sha256'],r['id'])
            im=Image.open(io.BytesIO(raw)).convert('RGB')
            im.thumbnail((266,160))
            x,y=i%4*270,i%24//4*184
            sheet.paste(im,(x,y))
            draw.text((x+2,y+161),f"{i+1} {r['profile']} {r['id']}")
            if i%24==23 or i+1==len(batch):
                sheet.crop((0,0,1080,y+184)).save(out/f'{i//24+1}.jpg',quality=94)
        print(Counter((r['profile'],r['split']) for r in batch))
        (out/'order.json').write_text(json.dumps(batch,indent=2),encoding='utf8')
if __name__=='__main__':
    main()

