from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,threading,time
import psutil
root=Path.cwd()
stage=Path("D:/MagicMRSourceCandidate/pet-box-20261221")
stage=stage/("base" if len(sys.argv)>2 else "candidate")
stage.mkdir(parents=True,exist_ok=True)
report=root/".codex-tmp"
branch="32482c23f773e49579f2d3f14c7e72ef03d7b859"
assert psutil.virtual_memory().available>=6.5*1024**3 and psutil.disk_usage("D:/").free>25*1024**3
assert not any(x.status=="LISTEN" and x.laddr.port==5005 for x in psutil.net_connections(kind="tcp"))
version=Path(__file__).parent.name+"-"+sys.argv[1]
names=("Start-ParkBridge.ps1","pet_head_bridge.py","pet_head_geometry.py","pose_bridge.py","tcp_server.py","detector_config.py","pose_availability.py","scene_protocol.py","scene_router.py","scene_profiles.json","discovery.py","model_artifact.py","test_scene_router.py","yolov8n.pt","weights/best_yolo26n_assgn2_v6_50e.pt")
def sha(b):return hashlib.sha256(b).hexdigest()
def git(p):return subprocess.check_output(["git","show",branch+":object-detection-demo/"+p],timeout=30)
files={}
for n in names:
 b=(root/"object-detection-demo"/n).read_bytes() if len(sys.argv)==2 and n in ['scene_router.py','Start-ParkBridge.ps1'] else git(n)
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
for truth in ('pet-stereo-source-20261121/truth.json','pet-tile-20261121/holdout-truth.json'):
 p=root/'Reports'/truth
 inputs[truth]=sha(p.read_bytes())
 for clip in json.loads(p.read_bytes())['clips']:
  for f in clip['frames']:
   b=Path(f['left']['path']).read_bytes()
   assert sha(b)==f['left']['sha256']
   frames[clip['subject']+'_'+str(f['frameIndex'])]=(960,540,b)
for path in sorted((report/'stereo-pet-public-20261121').glob('*.m2ts')):
 c=cv2.VideoCapture(str(path))
 for j in range(25):
  ok,img=c.read()
  if ok and j in (4,14,24):
   ok,b=cv2.imencode('.jpg',cv2.resize(img[:,:img.shape[1]//2],(640,360),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,90])
   frames[path.stem+'-'+str(j)]=(640,360,b.tobytes())
 c.release()
rows=[]
started=time.monotonic()
with log.open('wb') as out:
 cmd=['pwsh','-NoProfile','-File',str(stage/'Start-ParkBridge.ps1'),'-Python',sys.executable]
 if len(sys.argv)>2:
  cmd=[sys.executable,'-B','-u',str(stage/'tcp_server.py'),'--host','127.0.0.1','--device','cpu','--headless','--prewarm-scene','room','--imgsz',sys.argv[2]]
  os.environ.update(OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',YOLO_OFFLINE='true')
 proc=psutil.Popen(cmd,stdout=out,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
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
  for session in range(1):
   with socket.create_connection(('127.0.0.1',5005),timeout=5) as client,client.makefile('rb') as reader:
    for i,(source,scene) in enumerate([(k,'pet') for k in frames],1):
     w,h,b=frames[source]
     stamp=time.time_ns()//1000000
     start=time.perf_counter()
     client.sendall(b'PICF'+bytes([2,{'room':4,'plant':5,'pet':6}[scene]])+struct.pack('<IqIII',i,stamp,w,h,len(b))+b)
     f=json.loads(reader.readline(65536))
     ms=round((time.perf_counter()-start)*1000,2)
     assert (f['scene'],f['frame_id'],f['timestamp'],f['width'],f['height'])==(scene,i,stamp,w,h)
     rows.append(dict(session=session,source=source,elapsed=ms,reply=f))
     pass
  time.sleep(.3)
 finally:
  stop.set();guard.join();shutdown()
  (lab/'rows.json').write_text(json.dumps(rows,indent=2))
  (lab/'resources.json').write_text(json.dumps(dict(samples=samples,guards=errors)))
assert not errors
profiles=json.loads((stage/'scene_profiles.json').read_text())
svc=log.read_text(errors='replace')
assert svc.count('[SceneRouter] Loaded auxiliary')==1 and svc.count('Client session ended')==1
assert 'Prewarmed room sha256='+files['yolov8n.pt'] in svc
ids=[set(),set()]
for row in rows:
 f=row['reply']
 assert f['status']=='OK' and f['weights_sha256']==files['yolov8n.pt']
 for det in f['detections']:
  assert det['class'] in profiles[f['scene']]['allowed'] and det['target_scene']==f['scene']
  ids[row['session']].add(det['instance_id'])
assert not ids[0]&ids[1]
assert len(rows)==78
(lab/'inputs.json').write_text(json.dumps(dict(files=files,inputs=inputs,cmd=cmd),indent=2))
print(version,len(rows),min(x[1] for x in samples))
