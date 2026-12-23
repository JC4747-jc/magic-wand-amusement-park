import sys,hashlib,subprocess,re,json,zipfile,io,struct
from pathlib import Path as P
from prepare import here as base,project,restored,match,root as repo,preserve,encode
assert __debug__
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_bytes())
folder=base/(base.name+'-r24')
previous=read(base.parent/'android-flow-20261218/acceptance.json')
assert restored()==1840
commit='b0d6c9991126beddcdced904d7d63033082ca77f'
assert not subprocess.check_output(['git','diff','--name-only','8bdae0d9',commit,'--','Assets','ProjectSettings','Packages'])
inputRows=read(base/'android-input.json')['payloadFiles']
assert sha(base/'android-input.json')=='df5b6bdddd978ac23ba1dd60a6b8ae23db5c1acd88b27f8a4162b83f91f93a79'
assert inputRows==read(folder/'source-input.json')['payloadFiles']==read(base/(base.name+'-r4')/'source-input.json')['payloadFiles']
assert len(inputRows)==1860
checks=read(base/(base.name+'-r4')/'validated.json')['marks']
lines=(folder/'build.log').read_text(errors='replace').splitlines()
assert all(any(x.startswith(m) for x in lines) for m in checks)
checkout=P(read(base/'android-input.json')['checkout'])
assert all(sha(checkout/x['path'])==x['sha256'] for x in inputRows)
r=read(folder/'build.log.resources.json')
assert r['outcome']=='FULL_BUILD_COMPLETED' and r['exitCode']==0 and not r['guardStop']
receipt=read(folder/'apk-source-assets.json')
inspection,=read(folder/'apk-structure.json')
assert all(inspection[k] for k in ('crc_pass','signature_pass','unaccepted_candidates_absent','packed_source_assets_pass'))
assert set(inspection['packed_required_sources'])<=set(receipt['sourceAssets'])
cs=set(re.findall('"([^"]+)"',(checkout/'Assets/Editor/ResourceBoundedAndroidBuild.cs').read_text(encoding="utf8").split('var required=new[]{')[1].split('};')[0]))
assert len(cs)==40 and cs<=set(receipt['sourceAssets'])
assert set(inspection['packed_required_sources'])==cs|{'Assets/Resources/MagicMR/NaturalModels/PixelSpider.asset','Assets/Resources/MagicMR/NaturalModels/PixelCockroach.asset'}
apk=folder/'AllScenesValidation.apk'
digest=sha(apk)
assert digest==receipt['sha256']==inspection['sha256']
assert inspection['packed_scenes']==previous['scenes'] and len(previous['scenes'])==15
sdk=P('D:/Unity/Hub/Editor/6000.0.26f1/Editor/Data/PlaybackEngines/AndroidPlayer/SDK')
tools=sdk/'build-tools/34.0.0'
package=subprocess.check_output([str(tools/'aapt.exe'),'dump','badging',str(apk)]).decode(errors='replace')
assert ("package: name='"+previous['package']+"'") in package
signature=subprocess.check_output([str(sdk.parent/'OpenJDK/bin/java.exe'),'-Xmx256m','-jar',str(tools/'lib/apksigner.jar'),'verify','--verbose',str(apk)]).decode()
assert 'Verified using v2 scheme (APK Signature Scheme v2): true' in signature
gradle=project/'Library/Bee/Android/Prj/IL2CPP/Gradle'
assert sha(gradle/'launcher/build/outputs/apk/release/launcher-release.apk')==digest
subprocess.run([str(sdk/'build-tools/34.0.0/zipalign.exe'),'-c','4',str(apk)],check=True)
with zipfile.ZipFile(apk) as z:
 assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
 root=gradle/'unityLibrary/src/main'
 exported=[p for p in (root/'assets/bin/Data').rglob('*') if p.is_file()]
 assert len(exported)>15
 for p in exported:
  with z.open(p.relative_to(root).as_posix()) as stream:
   assert hashlib.file_digest(stream,'sha256').hexdigest()==sha(p),p
 libs=[n for n in z.namelist() if n.startswith('lib/arm64-v8a/') and n.endswith('.so')]
 assert len(libs)==16
 order=[s.decode() for s in re.findall(rb'Assets/Scenes/[A-Za-z0-9_]+\.unity',z.read('assets/bin/Data/globalgamemanagers'))]
 assert order==previous['scenes'] and order[0].endswith('/BridgeStereoFusion.unity')
 for i in range(15):assert z.getinfo(f'assets/bin/Data/level{i}').file_size>0
 data=z.read('assets/bin/Data/Managed/Metadata/global-metadata.dat')
 for token in ['ShowMore','get_HasMore','SpansTwoPots','ReleaseExpiredDiscoverySelection','EndPlantFrame','ConfirmSelectedDepth','ParkStereoReceiver']:
  assert token.encode()+b'\0' in data,token
 assert b'EditorReplayHead\0' not in data
 lib='lib/arm64-v8a/libil2cpp.so'
 raw=z.read(lib)
 native=hashlib.sha256(raw).hexdigest()
 assert raw==(root/'jniLibs/arm64-v8a/libil2cpp.so').read_bytes()
 sig=bytes.fromhex('040000001400000003000000474e5500')
 offset=raw.index(sig,0,65536)+len(sig)
 build=raw[offset:offset+20].hex()
 meta={'target':project/'Library/Bee/artifacts/Android/d8kzr/libil2cpp.so'}
 import struct,io
 def machine_code(f):
  h=f.read(65536)
  assert h[:6]==bytes.fromhex('7f454c460201') and h[18:20]==bytes.fromhex('b700') and sig+bytes.fromhex(build) in h
  pos=struct.unpack_from('<Q',h,40)[0]
  stride,count,strings=struct.unpack_from('<HHH',h,58)
  def section(i):
   f.seek(pos+i*stride)
   return struct.unpack('<IIQQQQIIQQ',f.read(64))
  table=section(strings)
  f.seek(table[4])
  names=f.read(table[5])
  sec,=[r for r in map(section,range(count)) if names[r[0]:].split(bytes(1),1)[0]==b'.text']
  assert sec[5]>0 and sec[2]&4
  f.seek(sec[4])
  return hashlib.sha256(f.read(sec[5])).hexdigest()
 with P(meta['target']).open('rb') as unstripped:
  code=machine_code(unstripped)
 assert code==machine_code(io.BytesIO(raw))
 proofNative=dict(source=commit,arm64BuildId=build,sha256=native,textSHA256=code,unstripped=sha(P(meta['target'])),methods={})
 sys.path.insert(0,str(base.parent/'android-release-1f890086'))
 from native_check import inspect_methods
 inspect_methods(project,proofNative)
 nativeHash=preserve(folder/'native.json',encode(proofNative))
 report=dict(source=commit,sha256=digest,bytes=apk.stat().st_size,nativeHash=nativeHash,arm64=build,methods=len(proofNative['methods']),scenes=order,metadata=hashlib.sha256(data).hexdigest(),exported=len(exported),assets=len(cs)+2,libs=len(libs),package=previous['package'],signatureV2=True,zipalign=True,crc=True,checks=checks,resources=sha(folder/'build.log.resources.json'),restored=1840,pico=False,installed=False)
 print(preserve(folder/'acceptance.json',encode(report)),digest)
