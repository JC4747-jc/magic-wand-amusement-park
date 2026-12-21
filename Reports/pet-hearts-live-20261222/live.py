from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,threading,time
import psutil
root=Path.cwd()
stage=Path("D:/MagicMRSourceCandidate/pet-hearts-live-20261222")
stage.mkdir(exist_ok=True)
report=root/".codex-tmp"
branch="8bef40525586b435066e5f91e9d1f0dc59b34df6"
assert psutil.disk_usage('D:/').free>25*1024**3
assert not any(x.status=="LISTEN" and x.laddr.port==5005 for x in psutil.net_connections(kind="tcp"))
mode=sys.argv[1]
assert mode in ('cat','dog') and sys.argv[2].isdigit()
version=Path(__file__).parent.name+"-"+mode+"-"+sys.argv[3]+"-r"+sys.argv[2]
names=("pet_head_bridge.py","pet_head_geometry.py","pose_bridge.py","tcp_server.py","detector_config.py","pose_availability.py","scene_protocol.py","scene_router.py","scene_profiles.json","discovery.py","model_artifact.py","test_scene_router.py","yolov8n.pt","weights/best_yolo26n_assgn2_v6_50e.pt")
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
tap=stage/"tap.py"
tap.write_bytes(Path(__file__).with_name("tap.py").read_bytes())
files["tap.py"]=sha(tap.read_bytes())
extra=[]
variant=sys.argv[3]
assert variant in ('default','fit','11s','occ736')
digest=files['yolov8n.pt']
if variant!='default':
 p=json.loads((stage/'scene_profiles.json').read_bytes())
 weight=root/'.codex-tmp/yolo-training/artifacts/pet-win-716-fit-20261219/best.pt'
 digest=sha(weight.read_bytes())
 if variant=='occ736':
  weight=root/'.codex-tmp/yolo-training/artifacts/pet-win-occlusion-20261218-1/best.pt'
  digest=sha(weight.read_bytes())
  assert digest=='1d46bd0234f6e8394934c111da0d683296fceade8a66b38ac39bfd4264267fa0'
 elif variant=='11s':
  weight=stage.parent/'pet-totalrecon-source-20261123/yolo11s.pt'
  digest=sha(weight.read_bytes())
  assert digest=='85a76fe86dd8afe384648546b56a7a78580c7cb7b404fc595f97969322d502d5'
 else:assert digest=='0b143f0f6ffab571b05187dec1bb7361fb957d7772f4eff88418280d1ed303d1'
 p['pet'].update(weights=str(weight),validation='DEV_ONLY')
 config=stage/(version+'.json')
 config.write_text(json.dumps(p))
 extra=['--profiles',str(config)]
 if variant=='occ736':extra.extend(['--imgsz','736'])
 files[variant+'.pt']=digest
 files['dev-config']=sha(config.read_bytes())
for path in (report/'pet-echo-20261221/Assets/Editor').glob('*.cs*'):
 dest=report/version/'Assets/Editor'/path.name
 dest.parent.mkdir(parents=True,exist_ok=True)
 data=path.read_bytes()
 if sys.argv[2] in ("2","3","4","5","6") and path.name=="PetLiveRecognitionMetric.cs":
  old=b"n <= 6; n++) samples.Add(MetricHand(OpenHand,.08f,near + Vector3.right * (n*.029f)"
  assert data.count(old)==1
  data=data.replace(old,old.replace(b"<= 6",b"<= 4").replace(b".029",b".042"))
 if sys.argv[2] in ('4','5','6') and path.name=='PetLiveRecognitionMetric.cs':
  marker=b'            var hearts=pool.Where(m=>m.gameObject.activeInHierarchy && m.transform.localScale.x>.04f).ToArray();'
  assert data.count(marker)==1
  data=data.replace(marker,Path(__file__).with_name('probe5.cs.txt' if sys.argv[2] in ('5','6') else 'probe.cs.txt').read_bytes())
 dest.write_bytes(data.replace(b'85a76fe86dd8afe384648546b56a7a78580c7cb7b404fc595f97969322d502d5',digest.encode()).replace(files['yolov8n.pt'].encode(),digest.encode()))
vt=stage/("tests-"+version+".txt")
subprocess.run([sys.executable,"-m","unittest","discover","-s",str(stage),"-p","test_scene_router.py","-v"],check=True,stdout=vt.open("w"),stderr=subprocess.STDOUT)
env={**os.environ,"OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","YOLO_OFFLINE":"true","PYTHONDONTWRITEBYTECODE":"1","PYTHONUNBUFFERED":"1"}
done=threading.Event()
samples=[]
stops=[]
log=stage/("service-"+version+".log")
unitylog=root/'Reports'/('bridge-live-pet-dog-metric' if mode=='dog' else 'bridge-live-pet-metric')/version/'unity.log'
assert not unitylog.exists() and not log.exists()
if '--dry' in sys.argv:
 raise SystemExit(subprocess.run(['pwsh','-NoProfile','-File',str(Path(__file__).with_name('run.ps1')),'-Mode',mode,'-RunId',version,'-Checkout','C:/Users/Administrator/.codex/worktrees/mr-jc-review-20261214/magic-wand-amusement-park']).returncode)
for _ in range(120):
 if psutil.virtual_memory().available>=6.05*1024**3:break
 time.sleep(1)
assert psutil.virtual_memory().available>=6.05*1024**3
runnerlog=(stage/("runner-"+version+"-"+str(time.time_ns())+".txt")).open("xb")
import gc
del b
gc.collect()
r=subprocess.Popen(["pwsh","-NoProfile","-File",str(Path(__file__).with_name("run.ps1")),"-Mode",mode,"-RunId",version,"-Checkout","C:/Users/Administrator/.codex/worktrees/mr-jc-review-20261214/magic-wand-amusement-park","-Run"],stdout=runnerlog,stderr=subprocess.STDOUT,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
deadline=time.monotonic()+165
while not unitylog.exists():
 if r.poll() is not None:raise SystemExit(r.returncode or 1)
 if time.monotonic()>deadline:
  r.wait(timeout=270)
  raise TimeoutError('Unity startup')
 time.sleep(.1)
if psutil.virtual_memory().available<5.4*1024**3:
 r.wait(timeout=270)
 raise RuntimeError('No service headroom')
sublog=log.open("wb")
process=subprocess.Popen([sys.executable,str(tap),version,"--device","cpu","--host","127.0.0.1","--headless","--prewarm-scene","pet",*extra],cwd=stage,env=env,stdout=sublog,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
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
 rc=r.wait(timeout=260)
finally:
 done.set()
 watcher.join(1)
 if process.poll() is None:process.terminate();process.wait(timeout=6)
 sublog.close()
 if r.poll() is None:r.wait(timeout=270)
 dest=Path(__file__).parent/version
 if dest.is_dir():
  (dest/"service-resources.json").write_text(json.dumps(dict(sourceBase=branch,inputs=files,testLogSha256=sha(vt.read_bytes()),serviceLogSha256=sha(log.read_bytes()),samples=samples,guardStops=stops,nativeExit=rc),indent=2)+"\n",encoding="utf-8")
  (dest/"service.log").write_bytes(log.read_bytes())
 raise SystemExit(rc if rc is not None and not stops else 1)
