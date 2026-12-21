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
bug=next(x for x in json.loads((art/'bugs-neighbors-20261221/candidate.json').read_bytes())['items'] if '529964184' in x['source'])
images={'bugs':(Path(bug['source']),'003f4395efed5ac671e42701662b223bdf2eaa140abb234445b7fdcdc748ad0e'),
'tree':(art/'public-tree-miti360-pilot-20261122/000003/left.jpg','93609e923d3344de4c423ef2cd502f979595e9de8019504ae5c117a67710fe0f'),
'statue':(root/'.codex-tmp/eth3d-statue-capture-20261123/frames-full-fov/pair-496-497-left.jpg','54b62e87bfcb6a1c8aaa648f51bb7125233f5d715dfbf161d4f0bc5fe7b91295')}
roaches={}
for x in json.loads((art/'bugs-neighbors-20261221/candidate.json').read_bytes())['items']:
 if x['split']=='dev' and 'inat-photo' in x['source'] and x['truth'] and x['truth'][0][0]=='Cockroach':
  from PIL import Image
  path=Path(x['source'])
  with Image.open(path) as im: assert im.size==(640,480)
  images[path.stem]=(path,x['image'])
  roaches[path.stem]=x['truth']
frames={}
for scene,(path,digest) in images.items():
 raw=path.read_bytes()
 assert sha(raw)==digest
 frames[scene]=(640,480,raw)
for i in range(31):
 if psutil.virtual_memory().available>=6.0*1024**3:break
 if i==30:raise SystemExit('RAM gate: '+str(psutil.virtual_memory().available/2**30))
 time.sleep(1)
lab.mkdir()
for key in pins:
 build(key,lab/key)
 profiles.update(json.loads((lab/key/'profile.json').read_bytes()))
if profiles:
 for scene,size in dict(tree=960,bugs=960,statue=640).items():
  profiles[scene]['inference_size']=size
if len(sys.argv)>4:
 profiles['bugs']['inference_size']=int(sys.argv[4])
cfg=lab/'profiles.json'
cfg.write_text(json.dumps(profiles))
log=lab/'service.log'
samples=[];errors=[];rows=[]
stop=threading.Event()
started=time.monotonic()
env=dict(os.environ,OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',YOLO_OFFLINE='true')
with log.open('wb') as out:
 proc=psutil.Popen(['pwsh','-NoProfile','-File',str(stage/'Start-ParkBridge.ps1'),'-Python',sys.executable,'-Profiles',str(cfg),'-Prewarm',sys.argv[2]],stdout=out,stderr=subprocess.STDOUT,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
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
   with socket.create_connection(('127.0.0.1',5005),timeout=15) as client,client.makefile('rb') as reader:
    tests=[('statue','statue')]*3
    tests += [(key,'bugs') for key in ['bugs',*roaches]]
    tests += [('tree','tree')]
    for example in (next(iter(roaches)), 'bugs'):
     tests += [(key,'discovery') for key in ('tree',example,'statue')]
    if session:tests=tests[-6:]+tests[:-6]
    if len(sys.argv)>3 and sys.argv[3]=='static':
     tests=[(key,'discovery') for key in images for _ in range(3)]
    for i,(source,scene) in enumerate(tests,1):
     w,h,b=frames[source]
     stamp=time.time_ns()//1000000
     start=time.perf_counter()
     client.sendall(b'PICF'+bytes([2,{'tree':1,'bugs':2,'statue':3,'discovery':7}[scene]])+struct.pack('<IqIII',i,stamp,w,h,len(b))+b)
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
assert len(rows)==2*len(tests)
ids=[set(),set()]
for j,row in enumerate(rows):
 f=row['reply'];scene=f['scene']
 if scene=='discovery':
  scene=list(pins)[j%3] if len(sys.argv)>3 and sys.argv[3]=='static' else {'tree':'tree','statue':'statue'}.get(row['source'],'bugs')
 assert f['status']=='OK' and f['weights_sha256']==pins[scene]['sha256'],f
 for det in f['detections']:
  assert det['class'] in profiles[scene]['allowed'] and det['target_scene']==scene
  ids[row['session']].add(det['instance_id'])
assert not ids[0]&ids[1]
