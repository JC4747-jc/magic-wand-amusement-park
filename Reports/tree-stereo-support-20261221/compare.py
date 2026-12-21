# Run after probe.py, from the repository root with .NET 11.
from pathlib import Path as P
import json,subprocess,hashlib,os,collections,shutil
d=P(__file__).resolve().parent
work=P('.codex-tmp/tree-miti-scale-20261221')
tmp=work.parent/d.name
tmp.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
src=read(d/'support.json')
for k,h in src['matcher'].items():assert sha(work/k)==h
inp=work/'support.json'
assert sha(inp)==src['inputHash']
for n in ['Probe.csproj','NuGet.Config']:shutil.copyfile(work/n,tmp/n)
shutil.copyfile('Assets/Scripts/Perception/Stereo/StereoPatchMatcher.cs',tmp/'StereoPatchMatcher.cs')
cs=(work/'Program.cs').read_text().replace('return new { item.Id, estimate, failure, samples };','''bool supported = failure==null && StereoPatchMatcher.HasTreeStereoSupport(
        File.ReadAllBytes(item.Left),File.ReadAllBytes(item.Right),640,480,samples);
    return new { item.Id, estimate, failure, samples, supported };''')
(tmp/'Program.cs').write_text(cs)
subprocess.run(['dotnet','build','Probe.csproj','-c','Release','--disable-build-servers','-m:1','-p:UseSharedCompilation=false'],cwd=tmp,check=True,timeout=45,env={**os.environ,'DOTNET_PROCESSOR_COUNT':'1','DOTNET_GCHeapHardLimit':'10000000'})
def run(folder):
 return subprocess.check_output(['dotnet',str(folder/'bin/Release/net11.0/Probe.dll'),str(inp)],timeout=60)
raw=run(work)
assert hashlib.sha256(raw).hexdigest()==src['outputHash']
before={r['Id']:r for r in json.loads(raw)}
after=run(tmp)
checks={}
for a in json.loads(after):
 n=a['Id']
 supported=a.pop('supported')
 assert a==before[n],n
 if ':' in n:continue
 reverse=before.get(n+':0')
 if not reverse:
  assert a['failure'] and not supported
  continue
 count=sum(p['inlier'] and q['valid'] for p,q in zip(a['samples'],reverse['samples'],strict=True))
 assert supported==(count>=2)
 checks[n]=dict(returned=count,match=src['records'][n]['match'],accepted=supported)
assert len(before)==len(json.loads(after))==src['jobs'] and len(checks)==37
stats=collections.Counter(('live' if n.startswith('live') else 'offline',v['match'],v['accepted']) for n,v in checks.items())
print(stats)
data=dict(source=src['source'],jobs=len(before),unchangedEstimatesAndSamples=True,matcher=sha(tmp/'StereoPatchMatcher.cs'),before=src['outputHash'],after=hashlib.sha256(after).hexdigest(),records=checks)
(d/'comparison.json').write_text(json.dumps(data,indent=1)+'\n')

