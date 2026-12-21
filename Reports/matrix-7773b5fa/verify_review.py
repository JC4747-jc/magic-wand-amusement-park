from pathlib import Path
import base64,csv,json,re,hashlib
d=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda b:hashlib.sha256(b).hexdigest()
page=(d/'PICO-7773b5fa.html').read_text(encoding='utf8')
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
assert '确认虚拟天花板' in page and '右侧部分出框' not in page
assert page.count('data:image/png;base64,')==38
assert '7377ddd5' not in page and 'd21214ff' not in page
assert all('触发后 '+r[6]+' 秒' in parts[r[7][:-4]] for r in rows[:28])
print('28 linked, 4 deferred, no PICO results')

assert '三帧对照' in parts['Willow-A'] and '嫩绿' in parts['Tree-C']
assert 'Four seasons' in page and 'Whomping willow' in page and '25b607c5' not in page
assert all(e['samples'][r[7]]['sha256']==r[8] for r in rows[:28])
imgs=re.findall('data:image/png;base64,([^"]+)',parts['Willow-A'])
assert len(imgs)==4 and [sha(base64.b64decode(x)) for x in imgs[1:]]==[x['sha256'] for x in e['selected']]
assert {x['run'] for x in e['samples'].values()}=={e['run']}

assert '48 厘米' in page and '2c6535a3' not in page

assert '37a550a8' not in page and '本版保留梦境气泡高度调整' in page

assert '5c6afcdb' not in page and '本版无石像配音' in page and '四行手势提示' in page
