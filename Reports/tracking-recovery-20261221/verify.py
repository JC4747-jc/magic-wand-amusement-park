"""Compare the production tracking and reply gates with deterministic XR inputs."""
from pathlib import Path
import subprocess as sp, json, hashlib

parent='bec32e8e692d774d29370e54b1d8dcf3b9415db3'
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
    bool capturePoseValid,headTracked,waiting;
    float maxAge=.3f,maxRecognitionAge=1.5f,capturedAt,lastReply,AcceptedResultAge;
    Pose capturePose;
    struct Sample {public long ns;public Pose pose;}
    List<Sample> poses=new();
    int spatialCount;
''' + lifecycle + update + reject + '''
    void Send(long timestamp){
''' + interpolate + '''
        expected++; waiting=true; capturedAt=(float)(timestamp/1e9); headRgb=new byte[1];
    }
    void Receive(string id){
        var f=new {frame_id=long.Parse(id),width=640,height=480};
''' + gates + spatial + '''
        spatialCount++;
    }
    void Tick(float t,int missing=0){
        Time.realtimeSinceStartup=t;
        InputDevices.missing=missing;
        Update();
    }
    public static void Main(){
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
    fixed=name=='after'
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
result['columns']=['mode','oldSpatialGatePasses','freshSpatialGatePasses']
result['modes']=['continuous','lost','positionMissing','rotationMissing','paused','disabled']
(folder/'evidence.json').write_text(json.dumps(result,indent=2)+'\n')

