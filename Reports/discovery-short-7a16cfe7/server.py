"""Local replay of 207 live replies, frames 24-25 occluded."""
from pathlib import Path
import socket, struct, json, hashlib, time
d=Path(__file__).resolve().parent
source=d.parent/'plant-status-547ea6c2'/'live-picf-replies.jsonl'
assert hashlib.sha256(source.read_bytes()).hexdigest()==json.loads((source.parent/'checks.json').read_bytes())['hashes'][source.name]
frames=list(map(json.loads,source.read_bytes().splitlines()))
with socket.socket() as server:
 server.bind(('127.0.0.1',5005))
 server.listen(1)
 server.settimeout(140)
 print('TCP server listening on 127.0.0.1:5005 REPLAY',flush=True)
 while True:
  client,_=server.accept()
  with client,client.makefile('rb') as stream:
   client.settimeout(60)
   while True:
    header=stream.read(30)
    if not header:break
    assert header[:6]==b'PICF\x02\x07',header
    i,stamp,w,h,n=struct.unpack('<IqIII',header[6:])
    assert 0<n<4000000 and (w,h)==(640,480)
    jpg=stream.read(n)
    assert len(jpg)==n
    f=dict(frames[i-1],frame_id=i,timestamp=stamp,width=w,height=h)
    print(i,stamp,hashlib.sha256(jpg).hexdigest(),flush=True)
    time.sleep(.04)
    client.sendall(json.dumps(f).encode()+b'\n')
