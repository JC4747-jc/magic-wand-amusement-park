from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,threading,time
import psutil
root=Path.cwd()
stage=Path("D:/MagicMRSourceCandidate/scene-switch-20261221")
stage.mkdir(exist_ok=True)
report=root/".codex-tmp"
branch="fdb82bba0a29106febf9b48af4e870f040f672f0"
assert psutil.virtual_memory().available>=6.5*1024**3 and psutil.disk_usage("D:/").free>25*1024**3
assert not any(x.status=="LISTEN" and x.laddr.port==5005 for x in psutil.net_connections(kind="tcp"))
version=Path(__file__).parent.name+"-"+sys.argv[1]
names=("Start-ParkBridge.ps1","pet_head_bridge.py","pet_head_geometry.py","pose_bridge.py","tcp_server.py","detector_config.py","pose_availability.py","scene_protocol.py","scene_router.py","scene_profiles.json","discovery.py","model_artifact.py","test_scene_router.py","yolov8n.pt","weights/best_yolo26n_assgn2_v6_50e.pt")
def sha(b):return hashlib.sha256(b).hexdigest()
def git(p):return subprocess.check_output(["git","show",branch+":object-detection-demo/"+p],timeout=30)
files={}
for n in names:
 b=(root/"object-detection-demo"/n).read_bytes() if n in ['scene_router.py','Start-ParkBridge.ps1'] else git(n)
 dest=stage/n
 dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists():dest.write_bytes(b)
 assert dest.read_bytes()==b,n
 files[n]=sha(b)
import cv2,socket,struct
cv2.setNumThreads(1)
samples=[]
stop=threading.Event()
errors=[]
lab=Path(__file__).parent/version
lab.mkdir()
log=lab/'service.log'
inputs={}
frames={}
for key,name in [('room','park-public-calibrated-replay-v2-20261121/Playroom/left.png'),('plant','park-plants-calibrated-20261121/Plants/left.png'),('cat','stereo-pet-public-20261121/cat014_03.m2ts'),('dog','stereo-pet-public-20261121/dog023_04.m2ts')]:
 p=report/name
 if p.suffix=='.m2ts':
  c=cv2.VideoCapture(str(p))
  for _ in range(5):ok,img=c.read()
  c.release()
  assert ok
  img=cv2.resize(img[:,:img.shape[1]//2],(640,360),interpolation=cv2.INTER_AREA)
 else:img=cv2.imread(str(p))
 ok,jpeg=cv2.imencode('.jpg',img,[cv2.IMWRITE_JPEG_QUALITY,90])
 assert ok
 frames[key]=(img.shape[1],img.shape[0],jpeg.tobytes())
 with p.open('rb') as f:inputs[name]=dict(sha=hashlib.file_digest(f,'sha256').hexdigest(),jpeg=sha(jpeg.tobytes()))
rows=[]
started=time.monotonic()
with log.open('wb') as out:
 proc=psutil.Popen(['pwsh','-NoProfile','-File',str(stage/'Start-ParkBridge.ps1'),'-Python',sys.executable],stdout=out,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 def shutdown():
  if proc.poll() is None:
   kids=proc.children(recursive=True)
   for child in reversed(kids):
    try:child.kill()
    except psutil.NoSuchProcess:pass
   if proc.poll() is None:proc.kill()
   psutil.wait_procs(kids,timeout=4)
  proc.wait(timeout=5)
 def watch():
  while not stop.wait(.3) and proc.poll() is None:
   try:
    ram=psutil.virtual_memory().available/1024**3
    rss=sum(x.memory_info().rss for x in [proc,*proc.children(recursive=True)])/1024**2
    elapsed=time.monotonic()-started
    samples.append([round(elapsed,2),round(ram,3),round(rss,2)])
    if ram<3.2 or rss>1500 or elapsed>95 or log.stat().st_size>8388608 or min(psutil.disk_usage(x).free for x in ('C:/','D:/'))<20*1024**3:
     errors.append(samples[-1]);shutdown();return
   except psutil.NoSuchProcess:pass
 guard=threading.Thread(target=watch,daemon=True)
 guard.start()
 try:
  while b'TCP server listening on 127.0.0.1:5005' not in log.read_bytes():
   assert proc.poll() is None and time.monotonic()-started<35,log.read_bytes()[-500:]
   time.sleep(.1)
  for session in range(2):
   with socket.create_connection(('127.0.0.1',5005),timeout=5) as client,client.makefile('rb') as reader:
    for i,(source,scene) in enumerate([('room','room'),('plant','plant'),('cat','pet'),('dog','pet'),('room','room'),('plant','plant'),('cat','pet'),('cat','room'),('plant','pet'),('room','plant'),('room','room')],1):
     w,h,b=frames[source]
     stamp=time.time_ns()//1000000
     start=time.perf_counter()
     client.sendall(b'PICF'+bytes([2,{'room':4,'plant':5,'pet':6}[scene]])+struct.pack('<IqIII',i,stamp,w,h,len(b))+b)
     f=json.loads(reader.readline(65536))
     ms=round((time.perf_counter()-start)*1000,2)
     assert (f['scene'],f['frame_id'],f['timestamp'],f['width'],f['height'])==(scene,i,stamp,w,h)
     rows.append(dict(session=session,source=source,elapsed=ms,reply=f))
     print(session,i,source,scene,ms,[x['class'] for x in f['detections']])
  time.sleep(.3)
 finally:
  stop.set();guard.join();shutdown()
  (lab/'rows.json').write_text(json.dumps(rows,indent=2))
  (lab/'resources.json').write_text(json.dumps(dict(samples=samples,guards=errors)))
assert not errors
profiles=json.loads((stage/'scene_profiles.json').read_text())
svc=log.read_text(errors='replace')
assert svc.count('[SceneRouter] Loaded auxiliary')==1 and svc.count('Client session ended')==2
assert 'Prewarmed room sha256='+files['yolov8n.pt'] in svc
ids=[set(),set()]
for row in rows:
 f=row['reply']
 assert f['status']=='OK' and f['weights_sha256']==files['yolov8n.pt']
 for det in f['detections']:
  assert det['class'] in profiles[f['scene']]['allowed'] and det['target_scene']==f['scene']
  ids[row['session']].add(det['instance_id'])
assert not ids[0]&ids[1]
for batch in (rows[:11],rows[11:]):
 for i,label in enumerate(['chair','PottedPlant','Cat','Dog','chair','PottedPlant','Cat',None,None,None,'chair']):
  ds=batch[i]['reply']['detections']
  assert (label in [x['class'] for x in ds]) if label else not ds,(i,label,ds)
 for i,j in [(0,4),(1,5),(2,6)]:
  assert {x['instance_id'] for x in batch[i]['reply']['detections']}&{x['instance_id'] for x in batch[j]['reply']['detections']}
result=dict(parent=branch,run=version,files=files,inputs=inputs,artifacts={p.name:sha(p.read_bytes()) for p in lab.iterdir()},sessions=2,frames=len(rows),loads=1,minimumRAM=min(x[1] for x in samples),peakSampleRSS=max(x[2] for x in samples),maxReply=max(x['elapsed'] for x in rows),utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
(Path(__file__).parent/'checks.json').write_text(json.dumps(result,indent=2)+'\n')
print('PASS',result['minimumRAM'],result['peakSampleRSS'],result['maxReply'])