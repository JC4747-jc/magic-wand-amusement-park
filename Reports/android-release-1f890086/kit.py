from pathlib import Path as P
import hashlib,json,zipfile,subprocess,sys,base64
d=P(__file__).resolve().parent
old=d.parent/'matrix-7773b5fa'
prior=d.parent/'android-buttons-0b89c666'
imgs=d.parent/'bronze-light-7773b5fa'
load=lambda p:json.loads(p.read_bytes())
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
prev=load(prior/'evidence.json')
proof=load(d/'acceptance.json')
apk=proof['sha256']
rev=proof['source']
assert proof['prior']==prev['apk'] and apk.startswith('660705fa')
def update(p):
 text=p.read_text('utf8')
 for a,b in [(prev['apk'],apk),(prev['source'],rev)]:
  text=text.replace(a,b).replace(a[:8],b[:8])
 return text
def save(name,s):(d/name).write_bytes(s.encode())
for n in ['validate_return.py','matrix.csv','review.json']:
 (d/n).write_bytes((old/n).read_bytes())
assert sha(d/'matrix.csv')==prev['hashes']['matrix.csv']
e=dict(apk=apk,source=rev,hashes={'matrix.csv':sha(d/'matrix.csv')},physical=False,reference=sha(old/'evidence.json'),referenceRun=prev['referenceRun'],scope='Historical comparison frames plus current bronze material playback. No device results.')
save('evidence.json',json.dumps(e,indent=2))
name='PICO-'+apk[:8]
page=update(prior/'PICO-aeca5bdb.html')
assert page.count('data:image/png;base64,')==40
save(name+'.html',page)
for p in [prior/'START.txt',prior/'PICO.txt']:
 save(p.name,update(p).rstrip()+'\n\n长遮挡重选（需电脑 YOLO）\n在 Entry 选择右盆并确认 Tracked 为 1。持续遮住右盆超过 5 秒，让邻盆留在画面中。确认旧选择消失且未误选邻盆。移开遮挡，重新选择右盆并确认定位后再施法。请录屏并记录是否需重做朝向和尺寸确认。\n')
save('test_export.cjs',update(prior/'test_export.cjs').replace('android-lock-e8103c34',prior.name).replace('!/cd816d2c','!/aeca5bdb|cd816d2c'))
subprocess.run(['node',str(d/'test_export.cjs'),sys.executable],check=True)
assert all(sha(old/(r['id']+'.png'))==r['sha256'] for r in load(d/'review.json'))
app=d/(d.name+'-r19')/'AllScenesValidation.apk'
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
