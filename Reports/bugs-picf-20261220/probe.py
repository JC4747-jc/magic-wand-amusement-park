from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,threading,time
import psutil
root=Path.cwd()
assert not any(p.info['name'].lower()=='unity.exe' for p in psutil.process_iter(['name']) if p.info['name'])
stage=Path("D:/MagicMRSourceCandidate/plant-main-live-20261218")
stage.mkdir(exist_ok=True)
report=root/".codex-tmp"
branch="fd009bad83844d12d7665e14e17d637067015ca4"
assert psutil.virtual_memory().available>=6.5*1024**3 and psutil.disk_usage("D:/").free>25*1024**3
assert not any(x.status=="LISTEN" and x.laddr.port==5005 for x in psutil.net_connections(kind="tcp"))
version=Path(__file__).parent.name+"-r3"
names=("pet_head_bridge.py","pet_head_geometry.py","pose_bridge.py","tcp_server.py","detector_config.py","pose_availability.py","scene_protocol.py","scene_router.py","scene_profiles.json","discovery.py","model_artifact.py","test_scene_router.py","yolov8n.pt","weights/best_yolo26n_assgn2_v6_50e.pt")
def sha(b):return hashlib.sha256(b).hexdigest()
def git(p):return subprocess.check_output(["git","show",branch+":object-detection-demo/"+p],timeout=30)
files={}
for n in names:
 b=git(n)
 dest=stage/n
 dest.parent.mkdir(parents=True,exist_ok=True)
 assert dest.read_bytes()==b,n
 files[n]=sha(b)
vt=stage/("tests-"+version+".txt")
subprocess.run([sys.executable,"-m","unittest","discover","-s",str(stage),"-p","test_scene_router.py","-v"],check=True,stdout=vt.open("w"),stderr=subprocess.STDOUT)
env={**os.environ,"OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","YOLO_OFFLINE":"true","PYTHONDONTWRITEBYTECODE":"1","PYTHONUNBUFFERED":"1"}
done=threading.Event()
samples=[]
stops=[]
log=stage/("service-"+version+".log")
sublog=log.open("wb")
import socket,struct
from PIL import Image
dest=Path(__file__).parent
cfg=stage/(version+'.json')
cfg.write_bytes((stage/'scene_profiles.json').read_bytes())
weight=(root/'.codex-tmp/yolo-training/artifacts/bugs-win-source-20261219-r1/best.pt').resolve()
digest=sha(weight.read_bytes())
assert digest=='005097ff9bbf0657600b7f936a879d851b6fb9c7145e95c005d2f7f619dc8bbe'
base=Path('D:/MagicMRTraining/yolo-cuda-20261118/datasets/six-candidate-dc27bb2691f4')
manifest=json.loads((root/'Reports/six-ready-20261219/manifest.json').read_bytes())
images=sorted((base/'bugs/valid/images').glob('*.jpg'))
assert len(images)==16
rows=[]
def send(pic,phase):
 data=pic.read_bytes()
 label=pic.parent.parent/'labels'/(pic.stem+'.txt')
 for p in (pic,label):assert sha(p.read_bytes())==manifest['files'][p.relative_to(base).as_posix()]
 with Image.open(pic) as im:w,h=im.size
 n=len(rows)+1
 sock.sendall(struct.pack('<4sBBIqIII',b'PICF',2,2,n,n*100,w,h,len(data))+data)
 a=json.loads(reader.readline())
 assert a['scene']=='bugs' and a['frame_id']==n and (a['width'],a['height'])==(w,h)
 a.pop('weights',None)
 a.update(phase=phase,image=pic.name,sha256=sha(data),labels=label.read_text().splitlines() if phase=='dev' else None)
 a['receivedSec']=round(time.monotonic()-start,5)
 rows.append(a)
 if phase=='default':
  assert a['status'].startswith('SCENE_NOT_CONFIGURED') and not a['detections']
 else:
  assert a['status']=='OK' and a['weights_sha256']==digest and a['model_validation']=='UNVALIDATED',a['status']
  for t in a['detections']:assert t['target_scene']=='bugs' and t['class'] in ['Spider','Cockroach'] and t['instance_id']
 print(n,phase,pic.stem,[t['class'] for t in a['detections']])
 return a['detections']
process=subprocess.Popen([sys.executable,str(stage/"tcp_server.py"),"--profiles",str(cfg),"--device","cpu","--host","127.0.0.1","--headless"],cwd=stage,env=env,stdout=sublog,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
start=time.monotonic()
def observe():
 owned=psutil.Process(process.pid)
 while not done.is_set() and process.poll() is None:
  try:
   elapsed=time.monotonic()-start
   ram=psutil.virtual_memory().available/1024**3
   family=[owned,*owned.children(recursive=True)]
   rss=sum(member.memory_info().rss for member in family if member.is_running())/1024**2
   samples.append(dict(elapsed=round(elapsed,3),freeRAMGiB=round(ram,3),serviceRSSMiB=round(rss,2)))
   if ram<3.2 or rss>1500 or elapsed>190 or psutil.disk_usage("D:/").free<20*1024**3 or log.stat().st_size>8*1024**2:
    stops.append(samples[-1]);process.kill();return
  except psutil.NoSuchProcess:return
  done.wait(.4)
watcher=threading.Thread(target=observe,daemon=True)
watcher.start()
rc=None
try:
 while b"TCP server listening on 127.0.0.1:5005" not in log.read_bytes():
  assert process.poll() is None and time.monotonic()-start<22
  time.sleep(.15)
 with socket.create_connection(('127.0.0.1',5005),timeout=16) as sock:
  reader=sock.makefile('rb')
  send(images[0],'default')
  profile=json.loads(cfg.read_bytes())
  assert profile['bugs']['weights'] is None
  profile['bugs']['weights']=str(weight)
  cfg.write_text(json.dumps(profile))
  seen={}
  for pic in images:
   det=send(pic,'dev')
   if len(det)==1 and rows[-1]['labels'] and manifest['classes']['bugs'][int(rows[-1]['labels'][0][0])]==det[0]['class']:
    seen.setdefault(det[0]['class'],pic)
  assert len(seen)==2
  empty=base/'room/valid/images/commons-115691381.jpg'
  for cls,pic in seen.items():
   def track(phase):
    det=send(pic,phase)
    assert len(det)==1 and det[0]['class']==cls
    return det[0]['instance_id']
   first=track('lock')
   assert track('repeat')==first
   assert not send(empty,'loss')
   time.sleep(.85)
   assert track('shortReturn')==first
   assert not send(empty,'away')
   time.sleep(1.8)
   assert not send(empty,'expiry')
   assert track('reacquire')!=first
  reader.close()
 rc=0
finally:
 done.set()
 watcher.join(1)
 if process.poll() is None:process.terminate();process.wait(timeout=6)
 sublog.close()
 (dest/'results-r3.json').write_text(json.dumps(dict(sourceBase=branch,inputs=files,testLogSha256=sha(vt.read_bytes()),serviceLogSha256=sha(log.read_bytes()),samples=samples,guardStops=stops,nativeExit=rc,rows=rows),indent=2)+'\n')
 assert not stops

