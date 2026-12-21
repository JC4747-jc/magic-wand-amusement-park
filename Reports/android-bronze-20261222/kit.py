from pathlib import Path as P
import hashlib,json,zipfile,subprocess,sys,base64
d=P(__file__).resolve().parent
old=d.parent/'matrix-7773b5fa'
prior=d.parent/'android-scroll-20261222'
imgs=d.parent/'bronze-light-7773b5fa'
load=lambda p:json.loads(p.read_bytes())
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
prev=load(old/'evidence.json')
proof=load(d/'acceptance.json')
apk=proof['sha256']
rev=proof['source']
assert proof['prior']==prev['apk'] and apk.startswith('70226728')
def update(p):
 text=p.read_text('utf8')
 for a,b in [(prev['apk'],apk),(prev['source'],rev)]:
  text=text.replace(a,b).replace(a[:8],b[:8])
 return text
def save(name,s):(d/name).write_bytes(s.encode())
for n in ['validate_return.py','matrix.csv','review.json']:
 (d/n).write_bytes((old/n).read_bytes())
assert sha(d/'matrix.csv')==prev['hashes']['matrix.csv']
e=dict(apk=apk,source=rev,hashes={'matrix.csv':sha(d/'matrix.csv')},physical=False,reference=sha(old/'evidence.json'),referenceRun=prev['run'],scope='Historical comparison frames plus current bronze material playback. No device results.')
save('evidence.json',json.dumps(e,indent=2))
section='<p>下方动作图沿用上一版编辑器回放，铜兽材质请以这里的新版近景为准。先看眼睛和侧腹花纹，再捏合切换卡通风格，食指画圈，观察伸展后四脚是否回到原位。</p>'
for n,title in [('idle-2.png','新版铜兽原色'),('stretch.png','卡通伸展')]:
 section+='<figure><img width="100%" alt="'+title+'" src="data:image/png;base64,'+base64.b64encode((imgs/n).read_bytes()).decode()+'"><figcaption>'+title+' · 编辑器近景</figcaption></figure>'
page=update(old/'PICO-7773b5fa.html')
mark='id=s2>历史石像</h2>'
assert page.count(mark)==1
name='PICO-'+apk[:8]
save(name+'.html',page.replace(mark,mark+section))
tip='4. 在 Statue 的 Virtual test 中切换 Bronze beast。先看角、眼睛和侧腹铜绿纹饰，再快速捏合松开切换卡通，食指画圈看伸展。回到原位后，记录四脚是否滑动。'
for p in [old/'START.txt',prior/'PICO.txt']:
 s=update(p)
 assert s.count('在电脑浏览器')==1
 save(p.name,s.replace('在电脑浏览器',tip+'\n在电脑浏览器'))
save('test_export.cjs',update(old/'test_export.cjs').replace('matrix-5c6afcdb','matrix-7773b5fa').replace('!/5c6afcdb','!/7773b5fa|5c6afcdb'))
subprocess.run(['node',str(d/'test_export.cjs'),sys.executable],check=True)
assert page.count('data:image/png;base64,')==38
assert (d/(name+'.html')).read_text('utf8').replace(section,'')==page
assert all(sha(old/(r['id']+'.png'))==r['sha256'] for r in load(d/'review.json'))
app=d/(d.name+'-r17')/'AllScenesValidation.apk'
assert sha(app)==apk
files=[app,d/'PICO.txt',d/'START.txt',d/(name+'.html')]
kit=d/(name+'-kit.zip')
if not kit.exists():
 with zipfile.ZipFile(kit,'x') as z:
  for p in files:z.write(p,p.name)
with zipfile.ZipFile(kit) as z:
 assert z.testzip() is None and z.namelist()==[p.name for p in files]
 for p in files:
  with z.open(p.name) as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==sha(p)
save('kit.json',json.dumps(dict(source=rev,zip=sha(kit),files={p.name:sha(p) for p in files}),indent=2))
print(sha(kit))