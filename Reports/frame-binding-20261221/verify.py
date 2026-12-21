"""Compare the production tracking and reply gates with deterministic XR inputs."""
from pathlib import Path
import subprocess as sp, json, hashlib

parent='68c8a33c52e5159d76e1fae546d87be094e66b5e'
folder=Path(__file__).resolve().parent
tmp=Path('.codex-tmp')/folder.name
tmp.mkdir(exist_ok=True,parents=True)
receiver=Path('Assets/Scripts/Perception/ParkStereoReceiver.cs')
policy=receiver.with_name('RecognitionReplyPolicy.cs')
def sha(data):
    return hashlib.sha256(data).hexdigest()
def git(p):
    return sp.check_output(['git','show',parent+':'+p.as_posix()])
assert git(policy)==policy.read_bytes()
result=dict(parent=parent,policy=sha(git(policy)),prior=sha(git(receiver)),updated=sha(receiver.read_bytes()))
capture=receiver.parent/'Stereo/PicoStereoCapture.cs'
sender=receiver.with_name('PicoYoloFrameSender.cs')
server=Path('object-detection-demo/tcp_server.py')
scene=Path('Assets/Scenes/BridgeStereoFusion.unity')
for pth in (capture,sender,server,scene):
    assert git(pth)==pth.read_bytes()
    result[str(pth)]=sha(git(pth))
assert '"timestamp": frame.timestamp' in server.read_text()
assert 'LastSentTimestampMs = timestampMs;' in sender.read_text()
pair=capture.read_text()
pair=pair[pair.index('    struct FrameCopy'):pair.index('    public Perception.StereoYoloLocator')]
import re
def guid(p):
    meta=Path(str(p)+'.meta')
    assert meta.read_bytes()==git(meta)
    return re.search(r'^guid: (\w+)',meta.read_text(),re.M)[1]
cg,sg,rg=map(guid,[capture,sender,receiver])
assert cg in scene.read_text() and sg in scene.read_text() and rg not in scene.read_text()
result['parkScenes']={}
for label in ['Tree','Bugs','Statue','Room','Plant','Pet']:
    park=scene.with_name('Park'+label+'.unity')
    assert git(park)==park.read_bytes()
    parts=dict(re.findall(r'^--- !u!114 &(-?\d+)\n(.*?)(?=^--- |\Z)',park.read_text(),re.M|re.S))
    def component(g):
        [i]=[i for i,b in parts.items() if g in b]
        assert '  m_Enabled: 1\n' in parts[i]
        return i
    cap,send,recv=map(component,[cg,sg,rg])
    def link(i,k):
        return re.search(r'^  '+k+r': \{fileID: (-?\d+)\}',parts[i],re.M)[1]
    assert link(cap,'parkReceiver')==recv and link(recv,'sender')==send
    assert '  simulation: 0\n' in parts[link(recv,'controller')]
    assert '  maxAge: 0.3\n' in parts[recv] and '  maxRecognitionAge: 1.5\n' in parts[recv]
    result['parkScenes'][label]=dict(sha256=sha(git(park)),capture=cap,sender=send,receiver=recv)
for sub in ['Editor','Editor-Application']:
    manifest=json.loads((folder/sub/'manifest.json').read_text(encoding='utf-8-sig'))
    assert manifest['exitCode']==0
    if sub=='Editor-Application':
        for p in [receiver,policy]:
            assert any(Path(f['path']).resolve()==p.resolve() and f['sha256']==sha(p.read_bytes()) for f in manifest['files'])
    result[sub]={k:manifest[k] for k in ['exitCode','sourceCount','referenceCount','candidateSha256','responseSha256']}
    result[sub]['resources']=json.loads((folder/sub/'resources.json').read_text(encoding='utf-8-sig'))

def extract(raw,name):
    s=raw.decode()
    def part(a,b):
        i=s.index(a)
        return s[i:s.index(b,i)]
    start=part('            float receivedAt=' if 'float receivedAt=' in s else '            float age=(float)((Now()', '            if(age<0')
    bind=part('            expected=sender.LastSentFrameId;', '            RememberHeadImage')
    assert s.count('waiting=true;')==1
    assert s.index('float age=(float)((Now()')<s.index('sender.TrySendTexture')<s.index('expected=sender.')
    lifecycle=part('        void OnDisable()', '        void OnDestroy()')
    update=part('        void Update()', '        public void AcceptPair(')
    interpolate=part('            bool found=false;', '            if(!found)Status=')
    # Skip JSON, recording and discovery. Enter with a valid positive reply.
    gates=part('            float resultAge=', '            var recorder=PicoStereoCapture.Active;\n            if(recorder &&')
    spatial=part('            if(!RecognitionReplyPolicy.AcceptSpatial(', '            bool located=false;')
    reject=part('        void RejectHead()', '        void EndHeadSession()')
    code='''using System;
using System.Collections.Generic;
using Perception;
class Probe {
    struct Vector3 { public static Vector3 Lerp(Vector3 a, Vector3 b,float t)=>a; }
    struct Quaternion {
        public static Quaternion operator *(Quaternion a, Quaternion b)=>a;
        public static Quaternion Slerp(Quaternion a,Quaternion b,float t)=>a;
    }
    record struct Pose(Vector3 position,Quaternion rotation);
    class Camera {
        public static Camera main=>null;
        public Camera transform=>this;
        public Camera parent=>this;
        public Quaternion rotation=>default;
        public Vector3 TransformPoint(Vector3 v)=>v;
        public static implicit operator bool(Camera c)=>c!=null;
    }
    static class XRNode { public const int CenterEye=0; }
    static class CommonUsages { public const int isTracked=1,devicePosition=2,deviceRotation=3; }
    class InputDevices {
        public static int missing;
        public static InputDevices GetDeviceAtXRNode(int n)=>new();
        public bool TryGetFeatureValue(int k,out bool v){v=missing!=k;return true;}
        public bool TryGetFeatureValue(int k,out Vector3 v){v=default;return missing!=k;}
        public bool TryGetFeatureValue(int k,out Quaternion v){v=default;return missing!=k;}
    }
    class Fake {
        public bool IsConnected=true;
        public int expired,reset;
        public Action<string> LineReceived;
        public void ExpirePhysicalTargets()=>expired++;
        public void Reset()=>reset++;
        public static implicit operator bool(Fake f)=>f!=null;
    }
    static class Time { public static float realtimeSinceStartup; }
    long Now()=>(long)(Time.realtimeSinceStartup*1e9);
    Fake controller=new(),petHead=new(),transport=new();
    void PollHeadSession(){}
    void EndHeadSession(){}
    string Status;
    byte[] headRgb;
    long lastId,expected;
    long? expectedTimestampMs;
    class Sender {public long LastSentFrameId,LastSentTimestampMs;}
    Sender sender=new();
    bool capturePoseValid,headTracked,waiting;
    float maxAge=.3f,maxRecognitionAge=1.5f,capturedAt,lastReply,AcceptedResultAge;
    Pose capturePose;
    struct Sample {public long ns;public Pose pose;}
    List<Sample> poses=new();
    int spatialCount;
''' + pair + lifecycle + update + reject + '''
    void Send(long timestamp,float delay=0){
''' + start + '''
''' + interpolate + '''
        Time.realtimeSinceStartup+=delay;
        sender.LastSentFrameId++;sender.LastSentTimestampMs=1800000000000+sender.LastSentFrameId;
''' + bind + '''
        headRgb=new byte[1];
    }
    void Receive(string id)=>Receive(id,-1);
    void Receive(string id,long stamp){
        var f=new {frame_id=long.Parse(id),timestamp=stamp<0?sender.LastSentTimestampMs:stamp,width=640,height=480};
''' + gates + spatial + '''
        spatialCount++;
    }
    void Tick(float t,int missing=0){
        Time.realtimeSinceStartup=t;
        InputDevices.missing=missing;
        Update();
    }
    static void Check(bool ok,string reason){if(!ok)throw new Exception(reason);}
    static void PairTests(){
        long l=0,r=0;
        var w=new PairWindow();
        bool Test(long x,long y,long want){
            var a=new FrameCopy{captureTime=x,rgba=new byte[]{(byte)(x/1000000)}};
            var b=new FrameCopy{captureTime=y};
            bool found=SelectPair(w,ref l,ref r,ref a,ref b);
            return found==(want>0) && (!found || (a.captureTime==want && b.captureTime==y && a.rgba[0]==(byte)(want/1000000)));
        }
        Check(Test(10000000,15000000,10000000),"5ms");
        Check(Test(10000000,15000000,0),"duplicate");
        Check(Test(30000000,35000001,0),"skew");
        Check(Test(60000000,0,0),"missing right");
        Check(Test(90000000,61000000,60000000),"delayed right");
        Check(l==90000000 && r==61000000,"cursor rollback");
        Check(Test(60000000,91000000,90000000),"recover buffered");
        Check(Test(80000000,90000000,0),"stale");
    }
    static Probe Begin(float delay){
        var a=new Probe();a.Tick(1);a.Tick(1.02f);a.Send(1010000000,delay);return a;
    }
    public static void Main(){
        PairTests();
        foreach(long stamp in new long[]{0,1800000000000,1800000000002}){
            var a=Begin(0);a.Receive("1",stamp);
            Check(a.waiting==FIXBIND && a.lastId==(FIXBIND?0:1),"wrong timestamp consumed");
            a.Receive("1");a.Receive("1");
            Check(!a.waiting && a.spatialCount==1,"valid after mismatch");
        }
        foreach(float delay in new float[]{.01f,.35f,1.55f}){
            var a=Begin(delay);a.Receive("1");
            Check(a.spatialCount==((FIXBIND && delay>.3f)?0:1),"age");
            Check(a.lastId==((FIXBIND && delay>1.5f)?0:1),"recognition age");
            Console.WriteLine($"delay {delay} recognized {a.lastId} spatial {a.spatialCount}");
        }
        for(int mode=0;mode<=MODES;mode++){
            var p=new Probe();
            p.Tick(1);p.Tick(1.02f);p.Send(1010000000);
            if(!p.capturePoseValid)throw new Exception("initial capture");
            if(mode<=3)p.Tick(1.04f,mode);
            PAUSE
            if(mode==5)p.OnDisable();
            if(FIXED && mode!=0 && (p.headRgb!=null || p.poses.Count!=0 || p.controller.expired==0 ||
               p.petHead.reset==0 || p.capturePoseValid || p.headTracked))throw new Exception("loss");
            p.Tick(1.06f);
            p.Receive("1");p.Receive("1");
            int old=p.spatialCount;
            if(p.lastId!=(mode==5?0:1))throw new Exception("recognition");
            if(old!=((!FIXED || mode==0)?1:0))throw new Exception("old spatial");
            if(mode!=0){
                p.Send(1030000000);p.Receive("2");
                if(p.spatialCount!=old)throw new Exception("cross-gap pose");
            }
            p.Tick(1.08f);p.Send(1070000000);
            p.Receive("1");
            if(!p.waiting)throw new Exception("old reply consumed new slot");
            p.Receive(p.expected.ToString());
            if(p.spatialCount!=old+1)throw new Exception("new pose");
            p.Send(1070000000);p.Tick(1.48f);p.Receive(p.expected.ToString());
            if(p.lastId!=p.expected || p.spatialCount!=old+1)throw new Exception("late");
            Console.WriteLine($"{mode} {old} {p.spatialCount-old}");
        }
    }
}'''
    fixed=True
    code=code.replace('FIXBIND',str(name=='after').lower())
    code=code.replace('MODES','5' if fixed else '3').replace('FIXED',str(fixed).lower()).replace('PAUSE','if(mode==4)p.OnApplicationPause(true);' if fixed else '')
    src=tmp/(name+'.cs')
    src.write_text(code)
    root=Path('C:/Program Files/dotnet')
    runtime=root/'shared/Microsoft.NETCore.App/11.0.0'
    dll=tmp/(name+'.dll')
    (tmp/(name+'.runtimeconfig.json')).write_text(json.dumps(dict(runtimeOptions=dict(tfm='net11.0',framework=dict(name='Microsoft.NETCore.App',version='11.0.0')))))
    sp.run(['dotnet',root/'sdk/11.0.100/Roslyn/bincore/csc.dll','-nologo','-parallel-','-nostdlib','-out:'+str(dll),
            *['-r:'+str(runtime/(x+'.dll')) for x in ['System.Private.CoreLib','System.Runtime','System.Console','System.Collections']],src,policy],timeout=20,check=True)
    rows=sp.check_output(['dotnet',dll],text=True,timeout=5).splitlines()
    result[name]=dict(rows=rows,probe=sha(src.read_bytes()))
    print(name,rows)

extract(git(receiver),'before')
extract(receiver.read_bytes(),'after')
result['pairTests']=['5ms','duplicate','over5ms','missingRight','delayedRight','cursor','buffer','stale']
result['timestampRejectedAfter']=['zero','previous','next']
result['columns']=['mode','oldSpatialGatePasses','freshSpatialGatePasses']
result['modes']=['continuous','lost','positionMissing','rotationMissing','paused','disabled']
(folder/'evidence.json').write_text(json.dumps(result,indent=2)+'\n')

