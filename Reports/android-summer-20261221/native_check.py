from pathlib import Path as P
import json,hashlib,re,subprocess,sys
d=P(__file__).parent
read=lambda p:json.loads(p.read_bytes())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
m=read(d/'candidate-input.json')
subprocess.run([sys.executable,d/'verify_inputs.py',m['gitHead']],check=True,stdout=subprocess.PIPE)
subprocess.run([sys.executable,d/'check_preflight.py'],check=True)
r=d/(d.name+'-r5')
meta=read(r/'prewarm.log.resources.json')
assert meta['exitCode']==0 and not meta['guardStop'] and meta['editorRpcNodes']==0
assert meta['dagSha256']==sha(P(meta['dag']))=='a3b7009ed9279610129707dd00ea68f81cbe43689f847b2dc1e05fcd227b64a4'
assert read(r/'source-input.json')['payloadFiles']==m['payloadFiles']
lib=P(meta['target'])
assert sha(lib)=='65c51f6277748f3933aed1481e72e85b9d3b613d5b8c2bf3d011838945e0b64a'
with lib.open('rb') as f:h=f.read(65536)
assert h[:5]==b'\x7fELF\x02' and h[18:20]==b'\xb7\x00'
i=h.index(bytes.fromhex('040000001400000003000000474e5500'))+16
bid=h[i:i+20].hex()
old=read(d.parent/'android-spell-20261221/acceptance.json')
assert bid!=old['arm64BuildId']
a=dict(source=m['gitHead'],sha256=sha(lib),arm64BuildId=bid,dag=meta['dagSha256'],sampleMinGiB=meta['minimumSampledFreeRAMGiB'],preflight=sha(d/'preflight.json'),receipt=sha(r/'prewarm.log.resources.json'),methods={},scope='Native ARM64 only, no APK or device approval')
for file,name,markers in [
 ('MagicMR__1.cpp','ParkActor_EmitForSeason',['___summerGust =','___summerGust','0.389999986f','0.939999998f']),
 ('MagicMR__1.cpp','ParkActor_PoseSeasonLeaf',['___summerGust','0.280','0.170','0.115','ParkActor_get_ConfirmedBottomWorld','Transform_set_position','___summerGust','1.17999995f','Transform_set_localScale']),
 ('MagicMR__5.cpp','RoomPhotoTransfer_Begin',['Camera_get_main','RoomPhotoTransfer_BeginFrom']),
 ('MagicMR__5.cpp','RoomPhotoTransfer_BeginFrom',['RoomPhotoTransfer_Prepare','RoomPhotoTransfer_Cancel','Quaternion_LookRotation','RoomPhotoTransfer_Draw'])]:
 p=lib.parent.parent/'il2cppOutput/cpp'/file
 t=p.read_bytes()
 hit,=re.finditer(rb'IL2CPP_EXTERN_C IL2CPP_METHOD_ATTR \S+ '+name.encode()+rb'_m\w+\s*\([^;]*?\)\s*\{',t)
 b=t[hit.start():t.index(b'\n}',hit.start())]
 k=0
 for marker in markers:
  assert marker.encode() in b[k:],(name,marker)
  k=b.index(marker.encode(),k)+len(marker)
 digest=hashlib.sha256(b).hexdigest()
 a['methods'][name]=dict(file=sha(p),body=digest,markers=markers)
(d/'native.json').write_text(json.dumps(a,indent=2)+'\n')
print(bid)