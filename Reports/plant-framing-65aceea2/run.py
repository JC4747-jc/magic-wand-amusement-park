from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,threading,time
import psutil
root=Path.cwd()
stage=Path("D:/MagicMRSourceCandidate/plant-pair-2b9216bb")
assert len(sys.argv)==2 and sys.argv[1] in ("paired",)
seed=stage
stage=seed.parent/("plant-framing-65aceea2-"+sys.argv[1])
stage.mkdir(exist_ok=True)

report=root/".codex-tmp"
branch='65aceea2e6126081d77f9f3bef79da8bcdcc2540'
assert psutil.virtual_memory().available>4.8*1024**3 and min(psutil.disk_usage(x).free for x in ("C:/","D:/"))>25*1024**3
assert not any(x.status=="LISTEN" and x.laddr.port==5005 for x in psutil.net_connections(kind="tcp"))
version=Path(__file__).parent.name+"-"+sys.argv[1]
names=("pet_head_bridge.py","pet_head_geometry.py","pose_bridge.py","tcp_server.py","detector_config.py","pose_availability.py","scene_protocol.py","scene_router.py","scene_profiles.json","discovery.py","model_artifact.py","test_scene_router.py","yolov8n.pt","weights/best_yolo26n_assgn2_v6_50e.pt")
def sha(b):return hashlib.sha256(b).hexdigest()
def git(p):return subprocess.check_output(["git","show",branch+":object-detection-demo/"+p],timeout=30)
files={}
for n in names:
 b=git(n)
 dest=stage/n
 dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists():
  if n.endswith('.pt'):dest.hardlink_to(seed/n)
  else:dest.write_bytes(b)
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
import zipfile,numpy as np
frames={}
meta={}
seen=set()
for path in sorted((root/'Reports').glob('plant-*/*.zip')):
    manifest=root/'TrainingData'/(path.parent.name+'.json')
    if not manifest.exists():continue
    cfg=json.loads(manifest.read_bytes())
    interior=path.name=='labels.zip'
    if not interior: assert sha(path.read_bytes())==cfg['archive_sha256']
    with zipfile.ZipFile(path) as z:
        for name in sorted(z.namelist()):
            if '/labels/' not in name or not name.endswith('.txt'):continue
            key=Path(name).stem
            if interior:
                row,=[r for r in cfg['records'] if str(r['id'])==key.split('-')[-1]]
                raw=Path(row['path']).read_bytes()
                assert sha(raw)==row['sha256']
            else:
                source,=[i for i in z.namelist() if '/images/' in i and Path(i).stem==key]
                raw=z.read(source)
            assert sha(raw) not in seen
            seen.add(sha(raw))
            img=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR)
            h,w=img.shape[:2]
            ratio=min(640/w,480/h)
            nw,nh=round(ratio*w),round(ratio*h)
            left,top=(640-nw)//2,(480-nh)//2
            scaled=cv2.resize(img,(nw,nh),interpolation=cv2.INTER_AREA)
            full=cv2.copyMakeBorder(scaled,top,480-nh-top,left,640-nw-left,cv2.BORDER_CONSTANT,value=(114,114,114))
            boxes=[]
            for line in z.read(name).decode().splitlines():
                c,x,y,bw,bh=map(float,line.split())
                assert c==0
                boxes.append([left+(x-bw/2)*nw,top+(y-bh/2)*nh,left+(x+bw/2)*nw,top+(y+bh/2)*nh])
            for quality in [90]:
                for factor in (1,1.5):
                    dx,dy=(0,0) if factor==1 else (107,80)
                    view=full if not dx else cv2.resize(full[dy:480-dy,dx:640-dx],(640,480),interpolation=cv2.INTER_LINEAR)
                    id_=key+'-'+str(factor)
                    assert id_ not in frames
                    ok,jpg=cv2.imencode('.jpg',view,[cv2.IMWRITE_JPEG_QUALITY,quality])
                    assert ok
                    frames[id_]=(640,480,jpg.tobytes())
                    meta[id_]=dict(photo=sha(raw),jpeg=sha(jpg.tobytes()),boxes=boxes,manifest=manifest.name,label=name,quality=quality,dx=dx,dy=dy)
assert len(frames)==100
(lab/'inputs.json').write_bytes(json.dumps(dict(source=branch,files=files,frames=meta,tests=sha(vt.read_bytes())),indent=2).encode())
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
  for session in range(1):
   with socket.create_connection(('127.0.0.1',5005),timeout=5) as client,client.makefile('rb') as reader:
    scene='plant'
    for i,source in enumerate(frames,1):
     w,h,b=frames[source]
     stamp=time.time_ns()//1000000
     start=time.perf_counter()
     client.sendall(b'PICF'+bytes([2,{'room':4,'plant':5,'pet':6,'discovery':7}[scene]])+struct.pack('<IqIII',i,stamp,w,h,len(b))+b)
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
