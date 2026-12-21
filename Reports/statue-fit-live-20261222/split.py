from pathlib import Path as P
import sys,hashlib,json,os,socket,subprocess,time,struct
d=P(__file__).resolve().parent
version=d.name+'-'+sys.argv[1]
b=d/version
stage=P('D:/MagicMRSourceCandidate/pet-reselect-20261221-fixed')
sys.path.insert(0,str(stage))
from scene_protocol import read_packet
src=P('D:/MagicMRSourceCandidate/20261120/.codex-tmp/statue-calibrated-hci-checks-statue-live-20261221-r9/live.jsonl')
assert hashlib.sha256(src.read_bytes()).hexdigest()=='52bbbd8bc84bce7df860fffb58bed792109aaa95c0531860bf7329aabc031721'
rows=[json.loads(l) for l in src.read_text(encoding='utf-8-sig').splitlines()]
assert len(rows)==204
request=stage/(version+'.request')
ready=stage/(version+'.ready')
assert not any(x.exists() for x in (b,request,ready))
env={**os.environ,'STATUE_WAIT':str(request),'STATUE_READY':str(ready),'DOTNET_GCConserveMemory':'9'}
with socket.socket() as s:
 s.bind(('127.0.0.1',5005))
 s.listen(1)
 s.settimeout(35)
 r=subprocess.Popen(['pwsh','-NoProfile','-File',str(d/'run.ps1'),'-Checkout','C:/Users/Administrator/.codex/worktrees/mr-jc-review-20261214/magic-wand-amusement-park','-Run','-Tag',sys.argv[1]],env=env)
 try:
  limit=time.monotonic()+175
  while not request.exists():
   if r.poll() is not None:raise SystemExit(r.returncode or 1)
   assert time.monotonic()<limit
   time.sleep(.2)
  ready.write_text('listening')
  for _ in range(4):
   conn,_=s.accept()
   conn.settimeout(6)
   if conn.recv(4,socket.MSG_PEEK):break
   conn.close()
   print('Disconnected before first packet')
  conn.settimeout(15)
  images={}
  with conn,conn.makefile('rb') as f,(b/'sent.jsonl').open('w') as records:
   for x in rows:
    n,t,w,h,jpg,scene=read_packet(f.read)
    assert (n,w,h,scene)==(x['frame_id'],x['width'],x['height'],x['scene'])
    key=hashlib.sha256(jpg).hexdigest()
    if key not in images:
     assert len(images)<2
     (b/(key+'.jpg')).write_bytes(jpg)
     images[key]=bool(x['detections'])
    assert images[key]==bool(x['detections'])
    x['timestamp']=t
    print(json.dumps([n,t,key]),file=records)
    conn.sendall((json.dumps(x)+'\n').encode())
   assert len(images)==2
   print('204 paired archived replies',images)
   r.wait(timeout=150)
 finally:
  r.wait(timeout=220)
sys.exit(r.returncode)
