"""Offline sensitivity analysis. Run at repository root, .NET 11, CPU only."""
from pathlib import Path as P
import hashlib,json,os,subprocess,shutil,psutil
out=P(__file__).resolve().parent
old=out.parent/'tree-stereo-support-20261221'
tmp=P('.codex-tmp')/out.name
tmp.mkdir(exist_ok=True)
pins={}
def sha(data):return hashlib.sha256(data).hexdigest()
def checked(p,h):
    raw=p.read_bytes()
    assert sha(raw)==h,p
    pins[p.resolve().relative_to(P.cwd()).as_posix()]=h
    return raw
def load(p,h):return json.loads(checked(p,h))
def guard():
    assert __debug__ and psutil.virtual_memory().available>=3*2**30 and shutil.disk_usage(tmp).free>20*2**30
guard()
cases=load(P('.codex-tmp/tree-miti-scale-20261221/support.json'),'06c4bc476a8eb4ef82f68b0aa8e66e6a112a81cd3d0d2313e8d05ab6d9f0c2c4')
checks=load(old/'comparison.json','8eb2f3ad06059c64a29d0a32502a615ac31fe21e256a1da6394620afaaadb6bb')
history=load(old/'picf-960.json','20c1eb6d56fc266a08d40c45e42f6fcec37859c03b5d5f78053e6955f7788ce4')
live,=[r for r in history['samples'] if r['folder']=='000005']
assert len(live['frames'])==5 and all('insufficient reciprocal tree matches' in r['status'] and not r['tracked'] and not r['selected'] for r in live['frames'])
scale=load(old.parent/'tree-miti-scale-20261221/results.json','d5cb4e6555df6009c6f578f44a5045fe24cf7ed84d3c9b5256055ec536426cc3')
boxes={b['case']:b for rows in scale['groups'].values() for r in rows for b in r['boxes']}
refs={k:load(old.parent/f'public-tree-miti360-{k}-20261122/result.json',h)['observations'] for k,h in [
('pilot','379b04bbf7938962d1a10017ac1a2db574bda39291d2213e3c4b8eab0ee97d24'),
('confirm','79554307925187427caa204d634e17ff4ab5c9bad414a10ef2f0f4d2d7d53e25')]}
jobs=[v for v in cases if ':' not in v['Id']]
assert len(jobs)==len(set(v['Id'] for v in jobs))==180
for v in jobs:
    key=v['Id']
    assert not v['CheckLeftRight']
    batch=key.split('-')[2 if key.startswith('live-') else 0]
    for side in ['Left','Right']:
        f=P(v[side])
        record=refs[batch][int(f.parent.name)-1]
        assert f.name==side.lower()+'.gray' and f.parent.name==record['folder']
        assert len(checked(f,record['files'][f.name]))==640*480
    if not key.startswith('live-'):
        assert (boxes[key]['failure'] is None)==(key in checks['records'])
        if key in checks['records']:assert checks['records'][key]['match']==(boxes[key]['iou']>=.5)
matcher=P('Assets/Scripts/Perception/Stereo/StereoPatchMatcher.cs')
receiver=P('Assets/Scripts/Perception/ParkStereoReceiver.cs')
cs=checked(receiver,'fe0f7899b2710675d786c641c569fd119e81518d38deb2c7c9a31f449b320195').decode().replace('\r','')
assert 'StereoPatchMatcher.HasTreeStereoSupport(left,right,640,480,treeSamples)' in cs
gate=cs[cs.index('string DepthFailure'):cs.index('static bool Finite')].strip()
(tmp/'StereoPatchMatcher.cs').write_bytes(checked(matcher,checks['matcher']))
for n in ['Probe.csproj','NuGet.Config']:
    (tmp/n).write_bytes(checked(P('.codex-tmp/tree-stereo-support-20261221')/n,{'Probe.csproj':'e170eb7256039ec6f19fac660a8cd3f30ad430174e6c92e36165ea9efd57e663','NuGet.Config':'e497501960554d323eef45860c14474958accd1ae7f3ae6f95b10e4c1d340401'}[n]))
program="""using System.Text.Json;
var inputs=JsonSerializer.Deserialize<Fixture[]>(File.ReadAllText(args[0]))!;
var results=new List<object>();
foreach(var v in inputs) {
    var left=File.ReadAllBytes(v.Left);
    var right=File.ReadAllBytes(v.Right);
    var gate=new ReceiverGate(v.MinDepth,v.MaxDepth);
    for(int dy=-2;dy<=2;dy++) for(int dx=-2;dx<=2;dx++) {
        if(dx==0 && dy==0)continue; // Centers already measured in comparison.json.
        var samples=new StereoPatchMatcher.Sample[9];
        var estimate=StereoPatchMatcher.EstimateDepth(left,right,640,480,v.CenterX+dx,v.CenterY+dy,
            v.Fx,v.Baseline,v.SpreadX,v.SpreadY,samples,false);
        bool valid=gate.DepthFailure(estimate)==null;
        bool accepted=valid && StereoPatchMatcher.HasTreeStereoSupport(left,right,640,480,samples);
        results.Add(new {v.Id,dx,dy,valid,accepted,z=valid?estimate.depthMeters:0});
    }
}
Console.WriteLine(JsonSerializer.Serialize(results));
record Fixture(string Id,string Left,string Right,float Fx,float Baseline,int CenterX,int CenterY,
               int SpreadX,int SpreadY,float MinDepth,float MaxDepth,bool CheckLeftRight);
sealed class ReceiverGate(float minDepth,float maxDepth) {
    public """+gate+"\n}"
(tmp/'Program.cs').write_bytes(program.encode())
inp=tmp/'jobs.json'
inp.write_bytes(json.dumps(jobs).encode())
env={**os.environ,'DOTNET_PROCESSOR_COUNT':'1','DOTNET_GCHeapHardLimit':'10000000','DOTNET_CLI_TELEMETRY_OPTOUT':'1'}
subprocess.run(['dotnet','build','Probe.csproj','-c','Release','--disable-build-servers','-m:1','-p:UseSharedCompilation=false'],cwd=tmp,env=env,timeout=45,check=True)
guard()
raw=subprocess.check_output(['dotnet',str(tmp/'bin/Release/net11.0/Probe.dll'),str(inp)],env=env,timeout=95)
rows=json.loads(raw)
assert len(rows)==4320
records={}
for i,v in enumerate(jobs):
    key=v['Id']
    local=rows[i*24:i*24+24]
    assert all(a['Id']==key for a in local)
    assert [(r['dx'],r['dy']) for r in local]==[(x,y) for y in range(-2,3) for x in range(-2,3) if x or y]
    orig=checks['records'].get(key)
    match=orig['match'] if orig else boxes[key]['iou']>=.5
    passed=[r for r in local if r['accepted']]
    codes=''.join('A' if r['accepted'] else 'R' if r['valid'] else '-' for r in local)
    center='-' if not orig else 'A' if orig['accepted'] else 'R'
    depth=[r['z'] for r in passed]
    records[key]=dict(match=match,center=center,grid=codes[:12]+center+codes[12:],passes=len(passed),
                      depthRange=[min(depth),max(depth)] if depth else None)
    if key.startswith('live-') or ('candidate-960' in key and passed):print(key,records[key])
data=dict(source='ed1f000cd0de193f7d2a20f66614e1720f7873e0',pins=pins,runner=sha(program.encode()),input=sha(inp.read_bytes()),output=sha(raw),count=len(rows),records=records)
file=out/'checks.json'
if not file.exists():file.write_bytes(json.dumps(data,indent=2).encode())
assert json.loads(file.read_bytes())==data
print(sha(file.read_bytes()))
