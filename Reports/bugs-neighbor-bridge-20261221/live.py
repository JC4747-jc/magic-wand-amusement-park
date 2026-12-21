from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,threading,time
import psutil
root=Path.cwd()
stage=Path("D:/MagicMRSourceCandidate/bugs-neighbor-bridge-20261221")
stage.mkdir(exist_ok=True)
report=root/".codex-tmp"
branch="fc58550bd33378ed8d0294a16b7b73fdc0fe7733"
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
 if not dest.exists():
  with dest.open("xb") as f:f.write(b)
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
cfg=stage/(version+'.json')
profile=json.loads((stage/'scene_profiles.json').read_bytes())
label=sys.argv[1].split('-')[0]
expected={'silver':'185c29586ab0f07fee5f845fe6daccf7bc648996916d4ab27a331347bcaa5f1b','positive':'863d2a49d253afa1eaff4bfa756f6fdf9e680b3e7ef0311c0092066d4e495d19'}
weight=root/f'.codex-tmp/yolo-training/artifacts/bugs-win-{label}-20261221-r1/best.pt'
assert profile['bugs']['weights'] is None and sha(weight.read_bytes())==expected[label]
for folder in ('bugs-contrast-20261221','silverfish-20261221'):
 for r in json.loads((root/'Reports'/folder/'binding.json').read_bytes())['records']+(json.loads((root/'Reports'/folder/'long-binding.json').read_bytes())['records'] if folder.startswith('silver') else []):
  if r['side']!='dev-eval':continue
  p=root/'.codex-tmp/yolo-training'/folder/'frames'/(r['key']+'.jpg')
  files[p.name]=sha(p.read_bytes())
  assert files[p.name]==r['frame']
profile['bugs']['weights']=str(weight)
folder=root/"Reports/bugs-neighbors-20261221"
plan=(folder/"candidate.json").read_bytes()
assert sha(plan)=="ea231a5d2ab30de9e9c13f28ed7487e52fe2086b5a742024aea014a017fdac66"
for a in json.loads(plan)["items"]:
 if a["split"]=="train-multi" or "123049918" in a["source"]:
  p=Path(a["source"])
  files[p.name]=sha(p.read_bytes())
  assert files[p.name]==a["image"]
overlay=json.loads((folder/"bugs-overlay.json").read_bytes())
assert overlay=={"deduplicate_overlaps":True} and not profile["bugs"].get("deduplicate_overlaps")
if sys.argv[1].startswith("positive-on"):profile["bugs"].update(overlay)
else:assert sys.argv[1].startswith("positive-off")
cfg.write_text(json.dumps(profile))
files['bugs.pt']=sha(weight.read_bytes())
files['test-config']=sha(cfg.read_bytes())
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
 # Release cold import pages only on the idle child owned by this invocation.
 if psutil.virtual_memory().available < 6.3*1024**3:
  import ctypes
  trim=ctypes.windll.psapi.EmptyWorkingSet
  trim.argtypes=[ctypes.c_void_p]
  assert process.poll() is None and trim(int(process._handle))
 print("Live service ready; using the saved Unity transport and sender",flush=True)
 r=subprocess.run(["pwsh","-NoProfile","-File",str(Path(__file__).with_name("run.ps1")),"-Checkout","C:/Users/Administrator/.codex/worktrees/mr-jc-review-20261214/magic-wand-amusement-park","-Run","-Tag",sys.argv[1]],check=False,env=env,timeout=205)
 rc=r.returncode
finally:
 done.set()
 watcher.join(1)
 if process.poll() is None:process.terminate();process.wait(timeout=6)
 sublog.close()
 dest=Path(__file__).parent/version
 if dest.is_dir():
  (dest/"service-resources.json").write_text(json.dumps(dict(sourceBase=branch,inputs=files,testLogSha256=sha(vt.read_bytes()),serviceLogSha256=sha(log.read_bytes()),samples=samples,guardStops=stops,nativeExit=rc),indent=2)+"\n",encoding="utf-8")
  (dest/"service.log").write_bytes(log.read_bytes())
 raise SystemExit(rc if rc is not None and not stops else 1)
