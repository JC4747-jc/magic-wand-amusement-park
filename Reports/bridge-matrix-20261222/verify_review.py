from pathlib import Path
import base64,csv,json,re,hashlib
d=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda b:hashlib.sha256(b).hexdigest()
page=(d/'PICO-ab264215.html').read_text(encoding='utf8')
e=read(d/'evidence.json')
assert e['source'] in page and e['apk'] in page
rows=list(csv.reader((d/'matrix.csv').read_text(encoding='utf-8-sig').splitlines()))[1:]
assert len(rows)==32 and all(r[4]=='暂停' for r in rows[28:])
assert all(r[-1]=='未测' for r in rows)
assert len(page.split('<article '))==29
parts={x.split('"')[1]:x.split('</article>')[0] for x in page.split('<article ')[1:]}
review=read(d/'review.json')
assert len(parts)==len(review)==28
for r,n in zip(rows,review):
 k=r[7][:-4]
 body=parts[k]
 assert k==n['id'] and n['note'] in body and 'data-effect="'+r[3]+'"' in body
 assert 'data-case="'+r[0]+'"' in body and '<option>未测</option>' in body
 img=base64.b64decode(re.search('data:image/png;base64,([^"]+)',body)[1],validate=True)
 assert sha(img)==r[8]==n['sha256'] and img==(d/r[7]).read_bytes()
assert sha((d/'matrix.csv').read_bytes())==e['hashes']['matrix.csv']
print('28 linked, 4 deferred, no PICO results')
