from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,threading,time
import psutil
root=Path.cwd()
base=Path("D:/MagicMRSourceCandidate/pet-reselect-20261221-fixed")
stage=base
stage.mkdir(exist_ok=True)
report=root/".codex-tmp"
branch="bb7ab92c70ea0ea7f931b1256dfac8c41cfbf98b"
profiles=Path(__file__).resolve().with_name("profiles.json")
model=Path(json.loads(profiles.read_bytes())['statue']['weights'])
source=json.loads((profiles.parent.parent/'statue-calibrated-hci-20261123/picf-result.json').read_bytes())
assert hashlib.sha256(model.read_bytes()).hexdigest()==source['weights_sha256']
for k,h in source['picture_source_sha256'].items():
 assert hashlib.sha256((root/'.codex-tmp/eth3d-statue-capture-20261123/frames-full-fov'/(k+'.jpg')).read_bytes()).hexdigest()==h

assert int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits']))>3072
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
env={**os.environ,"OMP_NUM_THREADS":"2","MKL_NUM_THREADS":"2","OPENBLAS_NUM_THREADS":"1","YOLO_OFFLINE":"true","PYTHONDONTWRITEBYTECODE":"1","PYTHONUNBUFFERED":"1"}
done=threading.Event()
samples=[]
stops=[]
log=stage/("service-"+version+".log")
request=stage/(version+".request")
ready=stage/(version+".ready")
assert not request.exists() and not ready.exists()
env.update(STATUE_WAIT=str(request),STATUE_READY=str(ready))
r=subprocess.Popen(["pwsh","-NoProfile","-File",str(Path(__file__).with_name("run.ps1")),"-Checkout","C:/Users/Administrator/.codex/worktrees/mr-jc-review-20261214/magic-wand-amusement-park","-Run","-Tag",sys.argv[1]],env=env)
limit=time.monotonic()+130
while not request.exists():
 if r.poll() is not None:raise SystemExit(r.returncode or 1)
 assert time.monotonic()<limit
 time.sleep(.25)
print("Unity scene ready, available GiB",psutil.virtual_memory().available/1024**3)
if psutil.virtual_memory().available<4.9*1024**3:
 ready.write_text("insufficient memory")
 r.wait(timeout=60)
 raise SystemExit(1)
sublog=log.open("wb")
process=subprocess.Popen([sys.executable,str(stage/"tcp_server.py"),"--device","cuda","--profiles",str(profiles),"--imgsz","640","--host","127.0.0.1","--headless"],cwd=stage,env=env,stdout=sublog,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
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
   if ram<3.2 or rss>2800 or elapsed>190 or psutil.disk_usage("D:/").free<20*1024**3 or log.stat().st_size>8*1024**2:
    stops.append(samples[-1]);process.kill();return
  except psutil.NoSuchProcess:return
  done.wait(.4)
watcher=threading.Thread(target=observe,daemon=True)
watcher.start()
rc=None
try:
 while b"TCP server listening on 127.0.0.1:5005" not in log.read_bytes():
  assert process.poll() is None and time.monotonic()-start<42
  time.sleep(.15)
 ready.write_text("listening")
 rc=r.wait(timeout=205)
finally:
 if not ready.exists():ready.write_text("service failed")
 done.set()
 watcher.join(1)
 if process.poll() is None:process.terminate();process.wait(timeout=6)
 sublog.close()
 print("Last sample", samples[-1:])
 dest=Path(__file__).parent/version
 if dest.is_dir():
  (dest/"service-resources.json").write_text(json.dumps(dict(sourceBase=branch,inputs=files,testLogSha256=sha(vt.read_bytes()),serviceLogSha256=sha(log.read_bytes()),samples=samples,guardStops=stops,nativeExit=rc),indent=2)+"\n",encoding="utf-8")
  (dest/"service.log").write_bytes(log.read_bytes())
raise SystemExit(rc if rc is not None and not stops else 1)
