from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,threading,time
import psutil
root=Path.cwd()
stage=Path("D:/MagicMRSourceCandidate/plant-pair-2b9216bb")
stage.mkdir(exist_ok=True)
assert len(sys.argv)==2 and sys.argv[1] in ("pc1","pc2","pc3")
report=root/".codex-tmp"
branch="ccad0462b2c918820cc7b84c070b3f1094464bf5"
assert psutil.virtual_memory().available>4.8*1024**3 and min(psutil.disk_usage(x).free for x in ("C:/","D:/"))>25*1024**3
assert not any(x.status=="LISTEN" and x.laddr.port==5005 for x in psutil.net_connections(kind="tcp"))
version=Path(__file__).parent.name+"-"+sys.argv[1]
names=("pet_head_bridge.py","pet_head_geometry.py","pose_bridge.py","tcp_server.py","detector_config.py","pose_availability.py","scene_protocol.py","scene_router.py","scene_profiles.json","discovery.py","model_artifact.py","test_scene_router.py","yolov8n.pt","weights/best_yolo26n_assgn2_v6_50e.pt")
def sha(b):return hashlib.sha256(b).hexdigest()
def git(p):return subprocess.check_output(["git","show",branch+":object-detection-demo/"+p],timeout=30)
files={}
for n in names:
 b=git(n)
 if sys.argv[1]!='pc1' and n in ('scene_router.py','test_scene_router.py'):
  b=(stage/n).read_bytes()
  assert sha(b)=={'scene_router.py': 'd77b1bff4b28becb79937586a97917feda270bd95882c0ca38fb245b29dd7d69', 'test_scene_router.py': '9148106ac5a13ef0fdc91207de846112b3c21d734d2ecd144a2777453c243813'}[n]
 dest=stage/n
 dest.parent.mkdir(parents=True,exist_ok=True)
 assert dest.read_bytes()==b,n
 files[n]=sha(b)
vt=stage/("tests-"+version+".txt")
subprocess.run([sys.executable,"-m","unittest","discover","-s",str(stage),"-p","test_scene_router.py","-v"],check=True,stdout=vt.open("w"),stderr=subprocess.STDOUT)
env={**os.environ,"OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","YOLO_OFFLINE":"true","PYTHONDONTWRITEBYTECODE":"1","PYTHONUNBUFFERED":"1"}
import cv2,socket,struct
cv2.setNumThreads(1)
samples=[]
stop=threading.Event()
errors=[]
lab=Path(__file__).parent/version
lab.mkdir()
log=lab/'service.log'
photo=root/'.codex-tmp/park-plants-calibrated-20261121/Plants/left.png'
assert sha(photo.read_bytes())=='26ab6b03b7035daec6bf238c93e907266d2307049431206a626ebcbaf4a7e172'
img=cv2.imread(str(photo))
h,w=img.shape[:2]
probe=sys.argv[1]=='pc3'
quality=85 if probe else 90
offsets=[0,0,0,4,8,12,16,12,8,4,0,-4,-8,-12,-16,-12,-8,-4,0,0,0]
if probe:
 offsets=[0,0,0]+list(range(3,25,3))+list(range(21,-25,-3))+list(range(-21,1,3))+[0,0]
frames={}
for shift in sorted(set(offsets)):
 left,right=max(shift,0),max(-shift,0)
 crop=img[:,right:w-left]
 shifted=cv2.copyMakeBorder(crop,0,0,left,right,cv2.BORDER_REPLICATE)
 ok,jpg=cv2.imencode('.jpg',shifted,[cv2.IMWRITE_JPEG_QUALITY,quality])
 assert ok
 frames[shift]=(w,h,jpg.tobytes())
(lab/'inputs.json').write_text(json.dumps(dict(source=branch,photo=sha(photo.read_bytes()),files=files,frames={k:sha(b) for k,(_,_,b) in frames.items()},tests=sha(vt.read_bytes())),indent=2))
rows=[]
started=time.monotonic()
with log.open('wb') as out:
 proc=psutil.Popen([sys.executable,str(stage/'tcp_server.py'),'--device','cpu','--host','127.0.0.1','--headless','--prewarm-scene','plant'],cwd=stage,env=env,stdout=out,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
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
    scene='plant'
    for i,source in enumerate(offsets,1):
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
