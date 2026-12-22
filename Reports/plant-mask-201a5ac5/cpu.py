from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,threading,time
import psutil
root=Path.cwd()
stage=Path("D:/MagicMRSourceCandidate/plant-track-2b9216bb")
stage.mkdir(exist_ok=True)
report=root/".codex-tmp"
branch="201a5ac5c9ad04da563c754ecf45d1fe83bde7a1"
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
env={**os.environ,"OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","YOLO_OFFLINE":"true","PYTHONDONTWRITEBYTECODE":"1","PYTHONUNBUFFERED":"1"}
out=Path(__file__).resolve().parent
photo=root/'.codex-tmp/park-plants-calibrated-20261121/Plants/left.png'
digest=sha(photo.read_bytes())
assert digest=='26ab6b03b7035daec6bf238c93e907266d2307049431206a626ebcbaf4a7e172'
if len(sys.argv)==1:
 assert psutil.virtual_memory().available>4.9*1024**3 and psutil.disk_usage('D:/').free>25*1024**3
 start=time.monotonic()
 samples=[]
 with (out/'cpu.log').open('wb') as log:
  child=subprocess.Popen([sys.executable,__file__,'cpu'],env=env,stdout=log,stderr=subprocess.STDOUT)
  proc=psutil.Process(child.pid)
  while child.poll() is None:
   try:rss=sum(m.memory_info().rss for m in [proc,*proc.children(recursive=True)] if m.is_running())/2**20
   except psutil.NoSuchProcess:continue
   free=psutil.virtual_memory().available/2**30
   samples.append((free,rss))
   if free<3.2 or rss>1500 or time.monotonic()-start>95 or log.tell()>2**20:
    child.kill();child.wait();raise RuntimeError('resource guard')
   time.sleep(.25)
 assert child.wait()==0,(out/'cpu.log').read_bytes()[-300:]
 (out/'resources.json').write_text(json.dumps(dict(minFreeGiB=min(x for x,y in samples),peakMiB=max(y for x,y in samples),inputs=files,source=branch,photo=digest,result=sha((out/'boxes.json').read_bytes())),indent=2))
 sys.exit()
sys.path.insert(0,str(stage))
os.chdir(stage)
import cv2,torch
from types import SimpleNamespace
import tcp_server as server
torch.set_num_threads(1)
cv2.setNumThreads(1)
cfg=server.InferenceConfig(device='cpu',half=False,imgsz=server.DEFAULT_IMGSZ,conf=server.DEFAULT_CONF,iou=server.DEFAULT_IOU,max_det=1)
model,device=server.load_model(cfg)
router=server.SceneRouter(model,server.WEIGHTS_PATH,server.PROFILE_CONFIG,server.run_yolo_predict,server.detections_from_result,cfg,device)
src=cv2.imread(str(photo))
rows=[]
for i in range(1,85):
 phase=((i-1)//2)%6
 dx=4*min(phase,6-phase)
 frame=cv2.copyMakeBorder(src,8,0,dx,0,cv2.BORDER_REPLICATE)[:480,:640].copy()
 edge=371 if 23<=i<=24 or 35<=i<=70 else 640
 frame[:,edge:]=92
 ok,jpg=cv2.imencode('.jpg',frame,[cv2.IMWRITE_JPEG_QUALITY,90])
 assert ok
 reply,_=router.infer(SimpleNamespace(scene='discovery',frame_id=i,image=cv2.imdecode(jpg,1)))
 assert reply['status']=='OK',reply
 rows.append(dict(n=i,dx=dx,edge=edge,elapsed=time.monotonic(),jpg=sha(jpg.tobytes()),weights=reply['weights_sha256'],boxes=reply['detections']))
 time.sleep(.09)
(out/'boxes.json').write_text(json.dumps(rows,indent=1))
