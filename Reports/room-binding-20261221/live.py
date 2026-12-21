from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,threading,time
import psutil
root=Path.cwd()
stage=Path("D:/MagicMRSourceCandidate/plant-main-live-20261218")
stage.mkdir(exist_ok=True)
report=root/".codex-tmp"
branch="4d99d8aef493719c6c7cb3879385d5b6083df805"
assert psutil.virtual_memory().available>=6.5*1024**3 and psutil.disk_usage("D:/").free>25*1024**3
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
 assert dest.read_bytes()==b,n
 files[n]=sha(b)
vt=stage/("tests-"+version+".txt")
subprocess.run([sys.executable,"-m","unittest","discover","-s",str(stage),"-p","test_scene_router.py","-v"],check=True,stdout=vt.open("w"),stderr=subprocess.STDOUT)
env={**os.environ,"OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","YOLO_OFFLINE":"true","PYTHONDONTWRITEBYTECODE":"1","PYTHONUNBUFFERED":"1"}
photo=root/'.codex-tmp/park-public-calibrated-replay-v2-20261121/Playroom/left.png'
fixture=Path('D:/MagicMRSourceCandidate/20261120/.codex-tmp/park-room-chain-fixture')
frames={'left.gray':'bd207a88e43540b38c4f8e0e2f460af50aaec3d54d166444bbdc4e97c42d1abb','right.gray':'8a40abe7d5dde0c6aa9a26656fe32465fb8668a0b2e20de0c95f3134349febc6','input.json':'8ada5edd128e1a400e3fa1dfd1cd21afce4cdc14e9b015f1ce7c29fcc8dbc040'}
for n,h in frames.items():assert sha((fixture/n).read_bytes())==h
frames['left.png']=sha(photo.read_bytes())
assert frames['left.png']=='53c6fb4bda1c757c90610ff889ec3f0f582bce835b4eb578e24fad08350da694'
env['ROOM_BINDING_SOURCE']=str(photo)
done=threading.Event()
samples=[]
stops=[]
log=stage/("service-"+version+".log")
sublog=log.open("wb")
process=subprocess.Popen([sys.executable,str(stage/"tcp_server.py"),"--device","cpu","--host","127.0.0.1","--headless"],cwd=stage,env=env,stdout=sublog,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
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
 print("Live service ready; using the saved Unity transport and sender",flush=True)
 r=subprocess.run(["pwsh","-NoProfile","-File",str(Path(__file__).with_name("run.ps1")),"-Tag",sys.argv[1],"-Run"],check=False,env=env,timeout=205)
 rc=r.returncode
finally:
 done.set()
 watcher.join(1)
 if process.poll() is None:process.terminate();process.wait(timeout=6)
 sublog.close()
 dest=Path(__file__).parent/version
 if dest.is_dir():
  (dest/"service-resources.json").write_text(json.dumps(dict(sourceBase=branch,inputs=files,frames=frames,testLogSha256=sha(vt.read_bytes()),serviceLogSha256=sha(log.read_bytes()),samples=samples,guardStops=stops,nativeExit=rc),indent=2)+"\n",encoding="utf-8")
  (dest/"service.log").write_bytes(log.read_bytes())
 raise SystemExit(rc if rc is not None and not stops else 1)
