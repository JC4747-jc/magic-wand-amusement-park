from pathlib import Path as P
import json,hashlib,re,subprocess,sys
d=P(__file__).parent
read=lambda p:json.loads(p.read_bytes())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
m=read(d/'candidate-input.json')
subprocess.run([sys.executable,d/'verify_inputs.py',m['gitHead']],check=True,stdout=subprocess.PIPE)
subprocess.run([sys.executable,d/'check_preflight.py'],check=True)
r=d/(d.name+'-r4')
meta=read(r/'prewarm.log.resources.json')
assert meta['exitCode']==0 and not meta['guardStop'] and meta['editorRpcNodes']==0
assert meta['dagSha256']==sha(P(meta['dag']))=='657cd6e5c36923cae1db8602bbf5916357a380e25778821e64a27e5e3bc4a237'
assert read(r/'source-input.json')['payloadFiles']==m['payloadFiles']
lib=P(meta['target'])
assert sha(lib)=='40d3007bbc6c4f866f7400595ca4cf4e5af15df135f5e7275c074bf539228979'
with lib.open('rb') as f:h=f.read(65536)
assert h[:5]==b'\x7fELF\x02' and h[18:20]==b'\xb7\x00'
i=h.index(bytes.fromhex('040000001400000003000000474e5500'))+16
bid=h[i:i+20].hex()
old=read(d.parent/'android-distance-20261221/acceptance.json')
assert bid!=old['arm64BuildId']
a=dict(source=m['gitHead'],sha256=sha(lib),arm64BuildId=bid,dag=meta['dagSha256'],sampleMinGiB=meta['minimumSampledFreeRAMGiB'],preflight=sha(d/'preflight.json'),receipt=sha(r/'prewarm.log.resources.json'),methods={},scope='Native ARM64 only, no APK or device approval')
for file,name,markers in [
 ('MagicMR__1.cpp','ParkActor_Build',['1.77999997f','1.21000004f','0.430000007f','LineRenderer_set_startWidth','0.00200000009f','LineRenderer_set_endWidth','0.00700000022f']),
 ('MagicMR__1.cpp','ParkActor_Update',['___selectionHighlight','Transform_Rotate','18.0f']),
 ('MagicMR__1.cpp','ParkActor_EmitForSeason',['(0.319999993f), (0.610000014f), (0.119999997f)','(0.779999971f), (0.959999979f), (0.270000011f)','Color_Lerp']),
 ('MagicMR__3.cpp','ParkFeedbackMeshes_FoldedLeaf',['Mesh_set_vertices','Mesh_set_triangles','Mesh_RecalculateNormals','Mesh_RecalculateBounds']),
 ('Assembly-CSharp.cpp','ParkSharedInterface_EnsureInterface',['446.0f','-0.469999999f','Transform_set_localPosition'])]:
 p=lib.parent.parent/'il2cppOutput/cpp'/file
 t=p.read_bytes()
 hit,=re.finditer(rb'IL2CPP_EXTERN_C IL2CPP_METHOD_ATTR \S+ '+name.encode()+rb'_m\w+\s*\([^;]*?\)\s*\{',t)
 b=t[hit.start():t.index(b'\n}',hit.start())]
 k=0
 for marker in markers:k=b.index(marker.encode(),k)+len(marker)
 digest=hashlib.sha256(b).hexdigest()
 if name in old['methods']:assert hashlib.sha256(b[b.index(b'void '+name.encode()):]).hexdigest()!=old['methods'][name]['bodySha256']
 a['methods'][name]=dict(file=sha(p),body=digest,markers=markers)
(d/'native.json').write_text(json.dumps(a,indent=2)+'\n')
print(bid)
