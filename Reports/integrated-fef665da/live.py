from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,threading,time
import psutil
if not __debug__ or os.environ.get("MAGIC_INTEGRATED_MODE")!="live":raise SystemExit("Use prepare.py")
root=Path.cwd()
stage=Path('D:/MagicMRSourceCandidate/integrated-fef665da-pc')
stage.mkdir(exist_ok=True)
report=root/".codex-tmp"
branch="2b17e56a43d9406b113312330fc675c5d2dc411a"
for _ in range(30):
 if psutil.virtual_memory().available>=6.25*1024**3:break
 time.sleep(2)
assert psutil.virtual_memory().available>=6.25*1024**3 and psutil.disk_usage("D:/").free>25*1024**3
assert not any(x.status=="LISTEN" and x.laddr.port==5005 for x in psutil.net_connections(kind="tcp"))
version=Path(__file__).parent.name+"-"+sys.argv[1]
names=("pet_head_bridge.py","pet_head_geometry.py","pose_bridge.py","tcp_server.py","detector_config.py","pose_availability.py","scene_protocol.py","scene_router.py","scene_profiles.json","discovery.py","model_artifact.py","test_scene_router.py","yolov8n.pt","weights/best_yolo26n_assgn2_v6_50e.pt")
def sha(b):return hashlib.sha256(b).hexdigest()
files={'pet_head_bridge.py': '2a2604533d5f92c3d7d8a53238efa56eb57ecd0789a5cb13de2dcca25c68919b', 'pet_head_geometry.py': '7c96cdd5ae0fc94eaa381138ccc9d8ce0030b0de5338097de973f73833573fc9', 'pose_bridge.py': '4344a1121e91de64898d861d2d60acae33ccfe09851d4d8d3153cf1f23be43cb', 'tcp_server.py': '4a56d5eed44c97e8c389e15420716a2e4c77a9fc177ce03214a9c34d4403662b', 'detector_config.py': 'b047405f41cd10523d6e51ab25ee8a1673a8219de8ce4ece7a684277b2f5640b', 'pose_availability.py': '10eef6f52a4ae9afca8b16e51be2179b83c0a30d1b498ac98cd969d0129367ee', 'scene_protocol.py': 'a073aadac3e351c3e972852480594e0d73a4f5753db04a61addb8bee78d14c10', 'scene_router.py': 'b9bc78d32e4b5f3f90c7d6ceca13a556a5cb1c8022a164fcf88fd270fa40e761', 'scene_profiles.json': '4c3a776c4133c60ff9be810630c1aa7002775230f98a03bb3fdfa020d78f8781', 'discovery.py': 'b91a3a354fdb05ba31c6e81ab4e248a1732c1a953c31a73e7b182f1be399c036', 'model_artifact.py': '521b330e8b38ee6a93fe6475e168d8dc90aa9a6bcad035db8d17e07ee1060cab', 'test_scene_router.py': '38c15fc43acc1fb01308c0fe4f0a10dfafb69671ae0dd114b1b1ec16bdc45856', 'yolov8n.pt': 'f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36', 'weights/best_yolo26n_assgn2_v6_50e.pt': '999bca4f5bf96aeed3ac0f1047e31530e4eb4584873c85dd5bd00031fc71fb3a'}
assert set(names)==set(files)
for n in names: assert sha((stage/n).read_bytes())==files[n],n
vt=Path(__file__).parent/("tests-"+version+".txt")
with vt.open("x") as logtests:
 subprocess.run([sys.executable,"-B","-m","unittest","discover","-s",str(stage),"-p","test_scene_router.py","-v"],check=True,stdout=logtests,stderr=subprocess.STDOUT,timeout=25)
env={**os.environ,"OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","YOLO_OFFLINE":"true","PYTHONDONTWRITEBYTECODE":"1","PYTHONUNBUFFERED":"1"}
done=threading.Event()
samples=[]
stops=[]
log=Path(__file__).parent/("service-"+version+".log")
signal=root/"Reports/bridge-plant-live-20261123"/version/"source-inputs.json"
assert not signal.exists()
unity=subprocess.Popen(['C:/Users/Administrator/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe',"-NoProfile","-File",str(Path(__file__).with_name("live.ps1")),"-Checkout","D:/MagicPark-2b17e56a-fix","-Run","-Tag",sys.argv[1]],env=env)
while not signal.exists():
 if unity.poll() is not None:raise SystemExit(unity.returncode or 1)
 time.sleep(.15)
if psutil.virtual_memory().available<5.4*1024**3:
 unity.wait()
 raise SystemExit("Insufficient memory for service")
sublog=log.open("xb")
process=subprocess.Popen([sys.executable,str(stage/"tcp_server.py"),"--device","cpu","--host","127.0.0.1","--headless","--prewarm-scene","plant"],cwd=stage,env=env,stdout=sublog,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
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
   if ram<3.35 or rss>1500 or elapsed>190 or psutil.disk_usage("D:/").free<20*1024**3 or log.stat().st_size>8*1024**2:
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
 # Reclaim cold pages of our own model loader before the editor's peak.
 import ctypes
 trim=ctypes.WinDLL('psapi').EmptyWorkingSet
 trim.argtypes=[ctypes.c_void_p]
 trim.restype=ctypes.c_int
 before=psutil.Process(process.pid).memory_info().rss
 assert trim(int(process._handle))
 after=psutil.Process(process.pid).memory_info().rss
 print('Service trim MiB',before>>20,after>>20,flush=True)
 print("Live service ready; using the saved Unity transport and sender",flush=True)
 rc=unity.wait()
finally:
 unity.wait()
 done.set()
 watcher.join(1)
 if process.poll() is None:process.terminate();process.wait(timeout=6)
 sublog.close()
 dest=Path(__file__).parent/version
 if dest.is_dir():
  (dest/"service-resources.json").write_text(json.dumps(dict(sourceBase=branch,candidateSha256='fef665da53f261488aa49426341ea7b6d78fd5b6bc06359f13d78c84cf166cef',trimBytes=[locals().get("before"),locals().get("after")],inputs=files,testLogSha256=sha(vt.read_bytes()),serviceLogSha256=sha(log.read_bytes()),samples=samples,guardStops=stops,nativeExit=rc),indent=2)+"\n",encoding="utf-8")
  (dest/"service.log").write_bytes(log.read_bytes())
 raise SystemExit(rc if rc is not None and not stops else 1)
