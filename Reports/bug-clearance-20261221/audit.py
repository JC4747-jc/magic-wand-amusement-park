from pathlib import Path as P
import sys,json,hashlib,subprocess
d=P(__file__).resolve().parent
read=lambda f:json.loads(f.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=d.parent/'android-lake-20261221'
base=read(a/'acceptance.json')
assert sha(a/'acceptance.json')=='b9a84a8f3a92dd6d82c1207682bab2a3e70a67656c8aa3f13a49275e5c6025c8'
assert sha(a/(a.name+'-r14')/'AllScenesValidation.apk')==base['sha256']
src=read(a/'candidate-input.json')
subprocess.run([sys.executable,a/'verify_inputs.py',src['gitHead']],check=True,stdout=subprocess.PIPE)
byPath={i['path']:i['sha256'] for i in src['payloadFiles']}
receipt=read(d.parent/'hci-delivery-evidence-20261122/verification.json')
history=read(d.parent/'effects-20261221/evidence.json')
audit=[]
for item in receipt['scenes']:
 name=item['path']
 assert name in base['scenes']
 proof=item['desktop_evidence']
 assert sha(P(proof['path']))==proof['sha256']
 entry=dict(scene=name,sceneHash=byPath[name],metaHash=byPath[name+'.meta'],apkIndex=base['scenes'].index(name),historical=proof,scope=item['desktop_scope'],pico=False)
 if P(name).stem.startswith('Park'):
  entry['virtualRoutes']={}
  for suite in ['ab','c','d']:
   path=d.parent/'effects-20261221'/(suite+'-routes.txt')
   assert sha(path)==history['checks'][suite]['hashes']['routes.txt']
   assert P(name).stem+': saved Bridge route' in path.read_text()
   entry['virtualRoutes'][suite]=sha(path)
 audit.append(entry)
assert len(audit)==14 and len(set(x['scene'] for x in audit))==14
(d/'scenes.json').write_text(json.dumps(dict(apk=base['sha256'],source=src['gitHead'],virtualSource=history['source'],scenes=audit),indent=2)+'\n')
print(len(audit))
