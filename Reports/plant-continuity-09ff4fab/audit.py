from pathlib import Path
import json,hashlib
d=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
proof=read(d/'verification.json')
assert proof['mode']=='recorded'
for f in ['trace.txt','live-picf-replies.jsonl','result.txt']:
 assert sha(d/('unity-'+f))==proof['hashes'][f]
assert sha(d/'Shift.cs.txt')==proof['editor']
rows=(d/'unity-trace.txt').read_text('utf-8-sig').splitlines()
entries=[x.split() for x in rows if x.startswith('StableButton ')]
old,new=[x.split()[2] for x in rows if x.startswith('Choose ')]
ids={x[2] for x in entries}
assert len(ids)==2 and old in ids and new not in ids
for identity in ids:
 assert [int(n) for _,n,k,b in entries if k==identity]==list(range(2 if identity==old else 6,23,2))
 assert len({b for _,n,k,b in entries if k==identity})==1
assert len({x[3] for x in entries})==2
assert all('Wait '+str(n)+' - - 0' in rows for n in range(36,63))
assert 'Choose 62 '+new in rows and 'Recast 80 '+new in rows
packets=(d/'packets.txt').read_text().splitlines()
assert 'REPLAY' in packets[0] and len(packets)==81
recorded=read(d.parent/'discovery-release-7a16cfe7'/'boxes.json')
actual=list(map(json.loads,(d/'unity-live-picf-replies.jsonl').read_bytes().splitlines()))
assert len(actual)==80
for n,(line,f) in enumerate(zip(packets[1:],actual),1):
 assert line.split()==[str(n),str(f['timestamp']),recorded[n-1]['jpg']]
 assert f==dict(recorded[n-1]['reply'],frame_id=n,timestamp=f['timestamp'],width=640,height=480)
for variant in ['Android','Editor','Editor-Application','Android-Application','Editor-EditorChecks']:
 manifest=read(d/variant/'manifest.json')
 assert manifest['exitCode']==0
 if variant.endswith('Application'):
  for name in ['DiscoverySelection','ParkSharedInterface']:
   assert sha(d.parents[1]/'Assets/Scripts/Perception'/(name+'.cs')) in {x['sha256'] for x in manifest['files']}
print('PASS 80 replay packets, 20 button observations, release, reselection, recast and compile inputs')
