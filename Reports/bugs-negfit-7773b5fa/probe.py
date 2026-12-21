from pathlib import Path
import hashlib,json,os,subprocess,sys,threading,time,socket,struct
import psutil
root=Path.cwd()
base=Path(__file__).resolve().parent
stage=root/'object-detection-demo'
td=base.parent/'park-candidates-7773b5fa'
sys.path.insert(0,str(td))
from candidate import build
def sha(b):return hashlib.sha256(b).hexdigest()
pins=json.loads((td/'pins.json').read_bytes())
profiles={}
lab=base/sys.argv[1]
assert lab.parent==base and sys.argv[1].isalnum()
assert min(psutil.disk_usage(x).free for x in ('C:/','D:/'))>25*1024**3
assert not any(x.status=='LISTEN' and x.laddr.port==5005 for x in psutil.net_connections(kind='tcp'))
art=base.parent
from PIL import Image
entries={}
frames={}
def add(key,path,digest,truth=None):
 path=Path(path)
 raw=path.read_bytes()
 assert sha(raw)==digest and key not in entries
 with Image.open(path) as im:
  assert im.format=='JPEG' and im.getexif().get(274,1)==1
  frames[key]=(*im.size,raw)
  entries[key]=dict(hash=digest,size=im.size,truth=truth)
for x in json.loads((art/'bugs-neighbors-20261221/candidate.json').read_bytes())['items']:
 if x['split']=='dev':
  add('bugs/'+Path(x['source']).stem,x['source'],x['image'],x['truth'])
for x in json.loads((art/'tree-context-20261221/plan.json').read_bytes())['diagnostic_images']:
 if x['split'] in ('room','statue','plant','pet'):
  assert x['role']=='previously_observed_diagnostic'
  add(x['image_id'],x['source_path'],x['sha256'])
for k,h in json.loads((art/'statue-calibrated-hci-20261123/picf-result.json').read_bytes())['picture_source_sha256'].items():
 add('eth3d/'+k,root/'.codex-tmp/eth3d-statue-capture-20261123/frames-full-fov'/(k+'.jpg'),h)
assert len(entries)==len(set(x['hash'] for x in entries.values()))==98
assert json.loads(json.dumps(entries))==json.loads((art/'bugs-scale-7773b5fa/scores.json').read_bytes())['inputs']
neg=root/'.codex-tmp/yolo-training/bugs-negative-7773b5fa/negative'
assert sha((neg/'negative.json').read_bytes())=='d77f8cdb8061346f03760e1a6e0377058da510e282ba3eaec6250022fb659577'
for x in json.loads((neg/'negative.json').read_bytes())['records']:
 add('train/'+x['key'],neg/'images'/(x['key'].replace('/','-')+'.jpg'),x['sha256'],[])
assert len(entries)==105
for i in range(31):
 if psutil.virtual_memory().available>=6.0*1024**3:break
 if i==30:raise SystemExit('RAM gate: '+str(psutil.virtual_memory().available/2**30))
 time.sleep(1)
lab.mkdir()
(lab/'inputs.json').write_text(json.dumps(entries,sort_keys=True))
build('bugs',lab/'bugs')
profiles=json.loads((lab/'bugs/profile.json').read_bytes())
profiles['bugs']['inference_size']=int(sys.argv[2])
assert sys.argv[2]=='640'
run='bugs-win-negfit-7773b5fa'
alt=root/'.codex-tmp/yolo-training/artifacts'/run/'best.pt'
result=json.loads(alt.with_name('report.json').read_bytes())
assert result['status']=='CANDIDATE_TRAINED_DEVELOPMENT_ONLY'
assert result['stats']['batches']==1320 and result['stats']['parameter_changed']
assert sha(alt.read_bytes())==result['best']==sys.argv[3]
pins['bugs']['sha256']=result['best']
profiles['bugs']['weights']=alt.as_posix()
cfg=lab/'profiles.json'
cfg.write_text(json.dumps(profiles))
log=lab/'service.log'
samples=[];errors=[];rows=[]
stop=threading.Event()
started=time.monotonic()
env=dict(os.environ,OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',YOLO_OFFLINE='true')
with log.open('wb') as out:
 proc=psutil.Popen(['pwsh','-NoProfile','-File',str(stage/'Start-ParkBridge.ps1'),'-Python',sys.executable,'-Profiles',str(cfg),'-Prewarm','bugs'],stdout=out,stderr=subprocess.STDOUT,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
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
   with socket.create_connection(('127.0.0.1',5005),timeout=15) as client,client.makefile('rb') as reader:
    tests=[(k,'bugs') for k in frames]
    for i,(source,scene) in enumerate(tests,1):
     w,h,b=frames[source]
     stamp=time.time_ns()//1000000
     start=time.perf_counter()
     client.sendall(b'PICF'+bytes([2,{'tree':1,'bugs':2,'statue':3,'discovery':7}[scene]])+struct.pack('<IqIII',i,stamp,w,h,len(b))+b)
     f=json.loads(reader.readline(65536))
     ms=round((time.perf_counter()-start)*1000,2)
     assert (f['scene'],f['frame_id'],f['timestamp'],f['width'],f['height'])==(scene,i,stamp,w,h)
     rows.append(dict(session=session,source=source,elapsed=ms,reply=f))

  time.sleep(.3)
 finally:
  stop.set();guard.join();shutdown()
  (lab/'rows.json').write_text(json.dumps(rows,indent=2))
  (lab/'resources.json').write_text(json.dumps(dict(samples=samples,guards=errors)))
assert not errors
assert len(rows)==len(entries)
for row in rows:
 f=row['reply']
 assert f['status']=='OK' and f['weights_sha256']==pins['bugs']['sha256']
 assert all(d['target_scene']=='bugs' and d['class']==d['class_name'] in ('Spider','Cockroach') for d in f['detections'])
print(len(rows), min(x[1] for x in samples),max(x[2] for x in samples))
