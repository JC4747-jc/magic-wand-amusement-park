from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,threading,time
import psutil
root=Path.cwd()
stage=Path("D:/MagicMRSourceCandidate/plant-main-live-20261218")
stage.mkdir(exist_ok=True)
report=root/".codex-tmp"
branch="5f9eacc3024debafc290e6543e3b3adde0533ea4"
# Wait for a short stable window for editor-only launch. YOLO waits until Play mode and a separate 5 GiB check.
stable=0
for attempt in range(60):
 free=psutil.virtual_memory().available/2**30
 stable=stable+1 if free>=6.0 else 0
 if stable>=3:break
 if attempt%15==0:print("Preflight RAM GiB",round(free,3))
 time.sleep(1)
assert stable>=3, "No stable memory window"
assert psutil.virtual_memory().available>=6.0*1024**3 and psutil.disk_usage("D:/").free>25*1024**3
assert not any(x.status=="LISTEN" and x.laddr.port==5005 for x in psutil.net_connections(kind="tcp"))
mode=sys.argv[1]
assert mode=='willow' and sys.argv[2].isdigit()
version=Path(__file__).parent.name+"-"+mode+"-r"+sys.argv[2]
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
pilot=root/'Reports/public-tree-miti360-pilot-20261122'
plan=json.loads((root/'Reports/tree-miti-distance-20261221/plan.json').read_bytes())
for dataset,folders in [('pilot',['000002','000003','000005']),('confirm',['000002'])]:
 base=root/('Reports/public-tree-miti360-'+dataset+'-20261122')
 rows=json.loads((base/'result.json').read_bytes())['observations']
 for sub in folders:
  row=rows[int(sub)-1]
  assert row['intrinsics']==rows[1]['intrinsics'] and row['baselineMetres']==rows[1]['baselineMetres']
  for name in ('left.jpg','left.gray','right.gray'):
   p=base/sub/name
   h=sha(p.read_bytes())
   assert h==row['files'][name]
   files[p.relative_to(root).as_posix()]=h
model=next(m for m in plan['models'] if m['name']=='candidate')
cfg=json.loads((root/'Reports/public-tree-miti360-hci-20261122/isolated-profiles.json').read_bytes())
cfg['tree'].update(weights=(root/model['path']).as_posix(),validation='MITI_SCALE_RESEARCH_ONLY')
files['tree.pt']=sha(Path(cfg['tree']['weights']).read_bytes())
assert files['tree.pt']==model['sha256']
config=stage/(version+'.json')
config.write_text(json.dumps(cfg,indent=2))
files['tree-config']=sha(config.read_bytes())
extra=['--profiles',str(config),'--imgsz',('640' if sys.argv[2]=='3' else '960'),'--conf','0.399','--iou','0.7']
vt=stage/("tests-"+version+".txt")
subprocess.run([sys.executable,"-m","unittest","discover","-s",str(stage),"-p","test_scene_router.py","-v"],check=True,stdout=vt.open("w"),stderr=subprocess.STDOUT)
env={**os.environ,"OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","YOLO_OFFLINE":"true","PYTHONDONTWRITEBYTECODE":"1","PYTHONUNBUFFERED":"1"}
done=threading.Event()
samples=[]
stops=[]
log=stage/("service-"+version+".log")
unitylog=root/'Reports'/'public-tree-miti360-hci-20261122'/version/'unity.log'
assert not unitylog.exists() and not log.exists()
gate=Path(__file__).resolve().parent/version
assert not gate.exists()
env['MITI_START_GATE']=str(gate)
r=subprocess.Popen(["pwsh","-NoProfile","-File",str(Path(__file__).with_name("run.ps1")),*(["-Willow"] if mode=="willow" else []),"-Trial",sys.argv[2],"-Checkout","C:/Users/Administrator/.codex/worktrees/mr-jc-review-20261214/magic-wand-amusement-park","-Run"],env=env,creationflags=subprocess.CREATE_NO_WINDOW)
deadline=time.monotonic()+75
while not (gate/'play-ready.txt').exists():
 if r.poll() is not None:raise SystemExit(r.returncode or 1)
 if time.monotonic()>deadline:
  r.wait(timeout=270)
  raise TimeoutError('Unity startup')
 time.sleep(.1)
# Windows releases the trimmed editor pages asynchronously.
samples_before=[]
for attempt in range(70):
 headroom=psutil.virtual_memory().available/2**30
 samples_before.append(headroom)
 if len(samples_before)>=3 and min(samples_before[-3:])>=5:break
 time.sleep(.2)
(gate/'headroom.json').write_text(json.dumps(samples_before))
print('Unity ready, available GiB',headroom,flush=True)
if min(samples_before[-3:])<5 or any(x.status=='LISTEN' and x.laddr.port==5005 for x in psutil.net_connections(kind='tcp')):
 (gate/'stop.txt').touch()
 r.wait(timeout=270)
 raise RuntimeError('No service headroom')
sublog=log.open("wb")
process=subprocess.Popen([sys.executable,str(stage/"tcp_server.py"),"--device","cpu","--host","127.0.0.1","--headless",*extra],cwd=stage,env=env,stdout=sublog,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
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
 (gate/'service-ready.txt').write_text(str(headroom))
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
  (dest/"service-resources.json").write_text(json.dumps(dict(editorStartGiB=free,serviceStartGiB=headroom,sourceBase=branch,inputs=files,testLogSha256=sha(vt.read_bytes()),serviceLogSha256=sha(log.read_bytes()),samples=samples,guardStops=stops,nativeExit=rc),indent=2)+"\n",encoding="utf-8")
  (dest/"service.log").write_bytes(log.read_bytes())
 raise SystemExit(rc if rc is not None and not stops else 1)






