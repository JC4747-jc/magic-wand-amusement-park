from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,threading,time
import psutil
root=Path.cwd()
stage=Path("D:/MagicMRSourceCandidate/pet-wire-20261222")
assert sys.argv[1] in ("default",)
raw=False
negative=sys.argv[1].startswith('neg-')
mode=sys.argv[1].removeprefix('raw-').removeprefix('neg-')
if raw:stage=stage/"raw"
stage.mkdir(parents=True,exist_ok=True)
report=root/".codex-tmp"
branch="c8021bf0f8a0cecf0dc3645ef623ae5ef69079d1" if not raw else "32482c23f773e49579f2d3f14c7e72ef03d7b859"
for attempt in range(31):
 if psutil.virtual_memory().available>=5.4*1024**3: break
 time.sleep(2)
assert psutil.disk_usage("C:/").free>20*1024**3
assert psutil.virtual_memory().available>=5.4*1024**3 and psutil.disk_usage("D:/").free>25*1024**3
assert not any(x.status=="LISTEN" and x.laddr.port==5005 for x in psutil.net_connections(kind="tcp"))
assert sys.argv[2]=='640'
assert sys.argv[3]=='center'

version=Path(__file__).parent.name+'-'+sys.argv[3]+'-'+sys.argv[2]+"-"+sys.argv[1]
names=("Start-ParkBridge.ps1","pet_head_bridge.py","pet_head_geometry.py","pose_bridge.py","tcp_server.py","detector_config.py","pose_availability.py","scene_protocol.py","scene_router.py","scene_profiles.json","discovery.py","model_artifact.py","test_scene_router.py","yolov8n.pt","weights/best_yolo26n_assgn2_v6_50e.pt")
def sha(b):return hashlib.sha256(b).hexdigest()
def git(p):return subprocess.check_output(["git","show",branch+":object-detection-demo/"+p],timeout=30)
files={}
for n in names:
 b=git(n)
 dest=stage/n
 dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists():dest.write_bytes(b)
 assert dest.read_bytes()==b,n
 files[n]=sha(b)
wrapper=stage/'wire.py'
wrapper.write_bytes(Path(__file__).with_name('wire.py').read_bytes())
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
  saved={f['frameIndex']:f['left']['sha256'] for f in clip['frames']}
  src=Path(clip['frames'][0]['left']['path']).parent.with_suffix('.m2ts')
  inputs[str(src)]=sha(src.read_bytes())
  cap=cv2.VideoCapture(str(src),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,1])
  try:
   for i in range(25):
    ok,img=cap.read()
    assert ok and img.shape==(1080,1920,3)
    if i<4:continue
    ok,buf=cv2.imencode('.jpg',img[::2,:960],[cv2.IMWRITE_JPEG_QUALITY,93])
    assert ok and (i not in saved or saved[i]==sha(buf))
    key=clip['subject']+'_'+str(i)
    inputs[key]=sha(buf)
    srcimg=cv2.imdecode(buf,cv2.IMREAD_COLOR)
    mapped=srcimg[30:510,160:800]
    ok,b=cv2.imencode('.jpg',mapped,[cv2.IMWRITE_JPEG_QUALITY,90])
    assert ok
    inputs['mapped-'+key]=sha(b)
    frames[key]=(640,480,b.tobytes())
  finally:cap.release()
assert len(frames)==210
runs={'prior':'pet-win-transfer-20261218','occlusion':'pet-win-occlusion-20261218-1','candidate':'pet-win-716-fit-20261219'}
if mode in runs:
 ref=root/'Reports/pet-716-results-20261219/comparison.json'
 assert sha(ref.read_bytes())=='e96732aa2712a738af8f16f726c733a0cd6b7ad2237b9052dd14e01e63aa0e51'
 weight=report/'yolo-training/artifacts'/runs[mode]/'best.pt'
 expected=json.loads(ref.read_bytes())['comparison']['runs'][mode]['best']
elif mode=='11s':
 weight=Path('D:/MagicMRSourceCandidate/pet-totalrecon-source-20261123/yolo11s.pt')
 expected='85a76fe86dd8afe384648546b56a7a78580c7cb7b404fc595f97969322d502d5'
else:
 assert mode in ('raw','default')
 weight=stage/'yolov8n.pt'
 expected=files['yolov8n.pt']
assert sha(weight.read_bytes())==expected
profile=json.loads((stage/'scene_profiles.json').read_bytes())['pet']
if mode!='default':profile.update(weights=str(weight),validation='DEV_ONLY')
config=lab/'profiles.json'
if mode=='default':config=stage/'scene_profiles.json'
else:config.write_text(json.dumps({'pet':profile}))
inputs['weight']=expected
rows=[]
started=time.monotonic()
with log.open('wb') as out:
 cmd=[sys.executable,'-B','-u',str(wrapper),'--record-pet',str(stage/'private'),'--host','127.0.0.1','--device','cpu','--headless','--prewarm-scene','pet','--imgsz',sys.argv[2],'--profiles',str(config.resolve())]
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
  for session in range(10):
   with socket.create_connection(('127.0.0.1',5005),timeout=5) as client,client.makefile('rb') as reader:
    for i,(source,scene) in enumerate([(k,'pet') for k in list(frames)[session*21:(session+1)*21]],1):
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
assert svc.count('[SceneRouter] Loaded auxiliary')==1 and svc.count('Client session ended')==10
assert 'Prewarmed pet sha256='+expected in svc
ids=[set() for _ in range(10)]
for row in rows:
 f=row['reply']
 assert f['status']=='OK' and f['weights_sha256']==expected and f['model_validation']==profile['validation']
 for det in f['detections']:
  assert det['class'] in profiles[f['scene']]['allowed'] and det['target_scene']==f['scene']
  ids[row['session']].add(det['instance_id'])
assert sum(map(len,ids))==len(set.union(*ids))
assert len(rows)==len(frames)
(lab/'inputs.json').write_text(json.dumps(dict(files=files,inputs=inputs,cmd=cmd),indent=2))
print(version,len(rows),min(x[1] for x in samples))

wire=[json.loads(line) for line in (stage/'private/wire.jsonl').read_text().splitlines()]
assert len(wire)==len(rows)==210
for w,row in zip(wire,rows,strict=True):
 f=row['reply']
 assert all(w[k]==f[k] for k in ['frame_id','timestamp','scene','width','height'])
 assert sha((stage/'private'/f"{w['frame_id']}-{w['timestamp']}.jpg").read_bytes())==w['sha256']==inputs['mapped-'+row['source']]
print('all JPEGs bound')
