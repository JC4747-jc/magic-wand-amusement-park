from pathlib import Path
import subprocess,json,hashlib,tempfile,os
d=Path(__file__).resolve().parent
root=d.parents[1]
source="09ff4fab6ab6f58a3df8fc302101f4b055ec0258"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files=[root/'Assets/Scripts/Perception'/(n+'.cs') for n in ('DetectionMessage','DiscoverySelection','ParkStereoReceiver','ParkSharedInterface')]
data=d.parent/'plant-live-9a88ba8e'/'responses.json'
inputs={}
for p in files+[data]:
 k=p.relative_to(root).as_posix()
 if p==files[1]:assert sha(p)=='b8340baec496f737f1ef8c0f3d47e4f114146ecc7f08e26e20058c7dd1c4630f'
 elif p==files[3]:assert sha(p)=="73b311bc39856575754b505413864d89b646a26c003971ee9311f04872f85707"
 else:assert sha(p)==hashlib.sha256(subprocess.check_output(['git','show',source+':'+k],cwd=root)).hexdigest()
 inputs[k]=sha(p)
dotnet=Path(os.environ['ProgramFiles'])/'dotnet'
compiler=dotnet/'sdk/11.0.100/Roslyn/bincore/csc.dll'
runtime=dotnet/'shared/Microsoft.NETCore.App/11.0.0'
def run(*args):
 return subprocess.run([dotnet/'dotnet.exe',*args],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=35,env=dict(os.environ,DOTNET_PROCESSOR_COUNT='1'))
with tempfile.TemporaryDirectory() as tmp:
 out=Path(tmp)/'probe.dll'
 out.with_suffix('.runtimeconfig.json').write_text(json.dumps(dict(runtimeOptions=dict(tfm='net11.0',framework=dict(name='Microsoft.NETCore.App',version='11.0.0')))))
 for cmd in [(compiler,'-nologo','-parallel-','-out:'+str(out),*['-r:'+str(p) for p in runtime.glob('System*.dll') if '.Native.' not in p.name],*files[:2],d/'Probe.cs'),(out,data)]:
  r=run(*cmd)
  assert not r.returncode,r.stdout[-700:]
 (d/'trace.txt').write_bytes(r.stdout.replace(b'\r\n',b'\n'))
rows=[x.split() for x in (d/'trace.txt').read_text().splitlines()]
assert len(rows)==80 and [int(x[0]) for x in rows if x[1]=='3']==[8,20,56,68,80]
print('visible', [int(x[0]) for x in rows if int(x[3])>=0 and int(x[0])%2==0])
print('release', next(x[0] for x in rows[2:] if x[-1]=='-'))
print('inputs',inputs)
