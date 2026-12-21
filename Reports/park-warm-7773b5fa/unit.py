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
assert psutil.virtual_memory().available>=6*1024**3
lab.mkdir()
log=lab/'service.log'
samples=[];errors=[];rows=[]
stop=threading.Event()
started=time.monotonic()
env=dict(os.environ,OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',YOLO_OFFLINE='true')
with log.open('wb') as out:
 proc=psutil.Popen([sys.executable,'-B','-X','utf8','-m','unittest','-v','test_tcp_reconnect','test_scene_router','test_profile_validation','test_model_artifact','test_discovery'],cwd=stage,stdout=out,stderr=subprocess.STDOUT,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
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
  assert proc.wait(timeout=90)==0
 finally:
  stop.set();guard.join();shutdown()
  (lab/'resources.json').write_text(json.dumps(dict(samples=samples,guards=errors)))
assert not errors
