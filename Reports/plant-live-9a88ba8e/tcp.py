from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,threading,time
import psutil
root=Path.cwd()
stage=Path("D:/MagicMRSourceCandidate/plant-track-2b9216bb")
stage.mkdir(exist_ok=True)
report=root/".codex-tmp"
branch="9a88ba8e9f6810c26898fafde482e19b262c29e7"
assert psutil.virtual_memory().available>4.9*1024**3 and psutil.disk_usage('D:/').free>25*1024**3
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
done=threading.Event()
samples=[]
stops=[]
log=stage/("service-"+version+".log")
dest=Path(__file__).resolve().parent
import cv2,socket,struct
cv2.setNumThreads(1)
photo=root/'.codex-tmp/park-plants-calibrated-20261121/Plants/left.png'
assert sha(photo.read_bytes())=='26ab6b03b7035daec6bf238c93e907266d2307049431206a626ebcbaf4a7e172'
orig=dest.parent/'discovery-release-7a16cfe7'/'packets.txt'
expected=orig.read_text().splitlines()[1:]
assert len(expected)==80 and sha(orig.read_bytes())=='104bfb98e46232e14e86ee872354548fd7a83882cd605d59a3bb79190d470a64'
src=cv2.imread(str(photo))
sublog=log.open("wb")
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

 rows=[]
 with socket.create_connection(('127.0.0.1',5005),timeout=6) as sock,sock.makefile('rb') as stream:
  for i in range(1,81):
   phase=((i-1)//2)%6
   dx=4*min(phase,6-phase)
   frame=cv2.copyMakeBorder(src,8,0,dx,0,cv2.BORDER_REPLICATE)[:480,:640].copy()
   if 24<=i<=55:frame[:,371:]=92
   ok,jpg=cv2.imencode('.jpg',frame,[cv2.IMWRITE_JPEG_QUALITY,90])
   digest=sha(jpg.tobytes())
   assert ok and expected[i-1].split()[2]==digest,i
   stamp=time.time_ns()//1000000
   sock.sendall(b'PICF\x02\x07'+struct.pack('<IqIII',i,stamp,640,480,jpg.size)+jpg.tobytes())
   f=json.loads(stream.readline(1048576))
   assert f['timestamp']==stamp and f['frame_id']==i and f['status']=='OK',f
   rows.append(dict(sha256=digest,reply=f,rttMs=time.time_ns()//1000000-stamp))
   time.sleep(.175)
 (dest/'responses.json').write_text(json.dumps(rows,indent=1))
 rc=0
finally:
 done.set()
 watcher.join(1)
 if process.poll() is None:process.terminate();process.wait(timeout=6)
 sublog.close()
 (dest/'tcp.log').write_bytes(log.read_bytes())
 (dest/'tcp.json').write_text(json.dumps(dict(source=branch,files=files,samples=samples,stops=stops,exitCode=rc,log=sha(log.read_bytes()),tests=sha(vt.read_bytes())),indent=2))
assert not stops
