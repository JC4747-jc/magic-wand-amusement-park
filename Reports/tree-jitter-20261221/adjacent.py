"""Inspect original centers and the one missing neighbor at the grid edge."""
from pathlib import Path as P
import json,hashlib,subprocess,os,psutil,shutil
out=P(__file__).resolve().parent
tmp=P('.codex-tmp')/out.name
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
assert __debug__ and sha(out/'checks.json')=='7d6d45201e9ee38e0ac418a0c3217f12ee95768c5e8d7213576859e012609966'
doc=read(out/'checks.json')
for p,h in doc['pins'].items():assert sha(P(p))==h
assert sha(tmp/'jobs.json')==doc['input'] and sha(tmp/'Program.cs')==doc['runner']
entries={v['Id']:v for v in read(tmp/'jobs.json')}
r=doc['records']
assert entries.keys()==r.keys()
key='live-960-pilot-000005'
alias='pilot-candidate-960-4-0'
assert {**entries[key],'Id':alias}==entries[alias]
v=entries[key]
assert v['CenterX']==479 and v['CenterY']==248
assert r[key]==r[alias] and r[key]['passes']==1 and r[key]['grid'][21]=='A'
# Index 21 is (-1,+2). Only its lower neighbor is outside the measured 5x5 window.
work=tmp/'edge'
work.mkdir(exist_ok=True)
for name in ('StereoPatchMatcher.cs','NuGet.Config','Probe.csproj'):
    assert sha(tmp/name) in doc['pins'].values()
    shutil.copyfile(tmp/name,work/name)
src=(tmp/'Program.cs').read_text()
src=src[:src.index('    for(int dy=')]+"""    {
        const int dx=-1,dy=3;
"""+src[src.index('        var samples='):]
(work/'Program.cs').write_bytes(src.encode())
path=work/'edge.json'
path.write_bytes(json.dumps([v]).encode())
env={**os.environ,'DOTNET_PROCESSOR_COUNT':'1','DOTNET_GCHeapHardLimit':'10000000','DOTNET_CLI_TELEMETRY_OPTOUT':'1'}
assert psutil.virtual_memory().available>=3*2**30 and shutil.disk_usage(work).free>20*2**30
subprocess.run(['dotnet','build','Probe.csproj','-c','Release','--disable-build-servers','-m:1','-p:UseSharedCompilation=false'],cwd=work,env=env,timeout=45,check=True)
edge,=json.loads(subprocess.check_output(['dotnet',str(work/'bin/Release/net11.0/Probe.dll'),str(path)],env=env,timeout=10))
assert (edge['Id'],edge['dx'],edge['dy'])==(key,-1,3)
neighbors=[r[key]['grid'][i] for i in (16,20,22)]+['A' if edge['accepted'] else 'R' if edge['valid'] else '-']
print(edge,neighbors)
results={}
for group in ('offline','live'):
    for match in (True,False):
        subset={k:v for k,v in r.items() if k.startswith('live')==(group=='live') and v['match']==match}
        accepted={k:v for k,v in subset.items() if v['center']=='A'}
        lost=[k for k,v in accepted.items() if not any(v['grid'][i]=='A' for i in (7,11,13,17))]
        results[group+str(match)]=dict(total=len(subset),accepted=len(accepted),lost=lost,remaining=len(accepted)-len(lost))
print(results)
report=dict(edge=edge,edgeRunner=sha(work/'Program.cs'),neighbors=neighbors,centers=results,approved=False)
f=out/'adjacent.json'
if not f.exists():f.write_bytes(json.dumps(report,indent=2).encode())
assert read(f)==report
print(sha(f))
