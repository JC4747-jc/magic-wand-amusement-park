"""Run the pinned C# packet writer against the capture-only Python listener on localhost."""
import io,json,subprocess,tempfile,threading,re,contextlib,os
from pathlib import Path
from unittest.mock import patch
from PIL import Image
import test_picf_usb as usb
from capture_picf_dataset import ROOT,SCENES,Limits,serve,CaptureSession,sha
from label_picf import check

base=ROOT/'Reports/android-flow-20261218'
prior='52ad42cc3bacfd398e9ca0a4e80c275ee65f629a'
scripts='Assets/Scripts/Perception/'
def git(ref,name):
    return subprocess.check_output(['git','show',ref+':'+name],cwd=ROOT,timeout=12)

def static(folder):
    trace=[]
    test=usb.UsbChecks('test_bridge_and_six')
    # Reuse just the serialized checks. The C# sender below replaces the Python fixture.
    with patch.object(usb,'ROOT',folder),patch.object(test,'loop',trace.append),contextlib.redirect_stdout(io.StringIO()):
        test.test_bridge_and_six()
    check(trace==list(range(1,7)),'profiles')

def harness(folder):
    def source(name):
        return (folder/name).read_text(encoding='utf-8-sig')
    sender=source(scripts+'PicoYoloFrameSender.cs')
    recv=source(scripts+'ParkStereoReceiver.cs')
    enum=re.search(r'public enum ParkScenario \{[^}]+\}',source('Assets/Scripts/MagicMR/ParkActor.cs'))[0]
    def part(start,end):
        a=sender.index(start)
        return sender[a:sender.index(end,a)]
    fields=part('public const uint ProtocolVersion','[SerializeField]')
    write=part('byte sceneId = SceneProfile;', 'if (!m_TcpClient.TrySend(')
    rent=part('byte[] RentPicfPacketBuffer(', 'Texture2D PrepareEncodeTexture')
    le=part('static void WriteU32LE(', '\n    }\n}')
    formula=re.search(r'sender.SceneProfile=(.*?);',recv)[1].replace('controller.scenario','scenario')
    check('m_TcpClient.TrySend(packet, 0, packetLen)' in sender and 'uint m_NextFrameId = 1;' in sender,'packet')
    check(recv.index('waiting=false; lastId=f.frame_id')<recv.index('f.status!="OK"') and
          'controller.ExpirePhysicalTargets(); return;' in recv.split('f.status!="OK"')[1].split('\n')[0],'status guard')
    return '''using System;
using System.Buffers;
using System.Net.Sockets;
using System.Text.Json;
using System.IO;
class Sender {
''' + enum + '\n' + fields + '\nbyte[] m_PicfPacketBuffer;\n'+rent+le+'''
void Send(string[] args) {
    var scenario=Enum.Parse<ParkScenario>(args[0],true);
    bool discoveryMode=false;
    byte SceneProfile='''+formula+''';
    byte[] jpeg=File.ReadAllBytes(args[1]);
    using var client=new TcpClient("127.0.0.1",int.Parse(args[2]));
    client.ReceiveTimeout=3000;
    using var stream=client.GetStream();
    using var reader=new StreamReader(stream);
    int width=640,height=480;
    long timestampMs=1700000000123;
    for(uint frameId=1;frameId<=2;frameId++) {
''' +write+'''
        stream.Write(packet,0,packetLen);
        using var doc=JsonDocument.Parse(reader.ReadLine());
        var f=doc.RootElement;
        long id=f.GetProperty("frame_id").GetInt64();
        int w=f.GetProperty("width").GetInt32(),h=f.GetProperty("height").GetInt32();
        if(!Perception.RecognitionReplyPolicy.AcceptRecognition(id,frameId,frameId-1,w,h,0.1f,1.5f)
            || Perception.RecognitionReplyPolicy.AcceptRecognition(id,frameId,frameId-1,w,h,2f,1.5f)
            || f.GetProperty("timestamp").GetInt64()!=timestampMs
            || f.GetProperty("scene").GetString()!=args[0]
            || f.GetProperty("status").GetString()!="CAPTURE_ONLY"
            || f.GetProperty("detections").GetArrayLength()!=0
            || f.GetProperty("saved").GetBoolean()!=(frameId==1)) throw new Exception("reply");
    }
}
static void Main(string[] args) {new Sender().Send(args);}
}'''

def execute(tmp):
    sdk=Path(os.environ['ProgramFiles'])/'dotnet'
    csc=sdk/'sdk/11.0.100/Roslyn/bincore/csc.dll'
    refs=sdk/'packs/Microsoft.NETCore.App.Ref/11.0.0/ref/net11.0'
    cs=harness(tmp)
    (tmp/'Sender.cs').write_text(cs,encoding='utf8')
    (tmp/'Sender.runtimeconfig.json').write_text(json.dumps(dict(runtimeOptions=dict(
        tfm='net11.0',framework=dict(name='Microsoft.NETCore.App',version='11.0.0')))))
    def call(args):
        subprocess.run([sdk/'dotnet.exe',*args],cwd=tmp,timeout=12,check=True)
    call([csc,'-nologo','-parallel-','-out:Sender.dll','Sender.cs',scripts+'RecognitionReplyPolicy.cs',
          *['-r:'+str(p) for p in refs.glob('*.dll')]])
    data=io.BytesIO()
    Image.new('RGB',(640,480),'navy').save(data,format='JPEG')
    (tmp/'fixture.jpg').write_bytes(data.getvalue())
    results={}
    for n,scene in enumerate(SCENES[1:7],1):
        sid='loop-'+scene
        cap=CaptureSession(tmp/sid,sid,scene,'editor_synthetic',Limits(seconds=10,idle_seconds=5))
        errors=[]
        threads=[]
        def worker(port):
            try:call(['Sender.dll',scene,'fixture.jpg',str(port)])
            except Exception as e:errors.append(e)
        def ready(addr):
            threads.append(threading.Thread(target=worker,args=(addr[1],)))
            threads[-1].start()
        serve(cap,port=0,ready=ready,stop_after_disconnect=True)
        threads[0].join(13)
        check(not threads[0].is_alive() and not errors and len(cap.records)==1,str(errors))
        frame=cap.records[0]
        check(frame['wire_scene']==scene and frame['sha256']==sha(data.getvalue()),scene)
        results[scene]=dict(id=n,packets=2,saved=1,synthetic=True)
    return dict(source=sha(cs.encode()),scenes=results)

def main():
    def pinned(name):
        raw=(ROOT/name).read_bytes()
        check(raw==git(prior,name),name)
        return json.loads(raw)
    a=pinned('Reports/android-flow-20261218/acceptance.json')
    apk=base/'android-flow-20261218-v6/AllScenesValidation.apk'
    check(sha(apk.read_bytes())==a['sha256'] and a['scenes'][0]=='Assets/Scenes/BridgeStereoFusion.unity','apk')
    frozen={r['path']:r['sha256'] for r in pinned('Reports/android-flow-20261218/candidate-input.json')['payloadFiles']}
    paths=list(pinned('Reports/usb-loop-1218/scene-check.json')['inputs'])
    paths.extend([scripts+t+'.cs' for t in ('RecognitionReplyPolicy','TcpClient','Stereo/PicoStereoCapture')])
    paths.append('Assets/Scripts/MagicMR/ParkActor.cs')
    hashes={}
    with tempfile.TemporaryDirectory(prefix='picf-sender-') as d:
        tmp=Path(d)
        for p in paths:
            old=git(a['sourceCommit'],p)
            current=git(prior,p)
            check(sha(old)==frozen[p] and current==(ROOT/p).read_bytes(),p)
            hashes[p]=dict(build=sha(old),current=sha(current))
            path=tmp/p
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(old)
        static(tmp)
        static(ROOT)
        check([k for k,v in hashes.items() if v['build']!=v['current']]==[scripts+'ParkSharedInterface.cs'],'delta')
        result=execute(tmp)
    result.update(inputs=hashes,apk=a['sha256'],build=a['sourceCommit'],current=prior,
                  scope='extracted C# packet writer, synthetic localhost, static scene check',pico_verified=False)
    report=ROOT/'Reports/picf-sender-20261219/sender.json'
    if report.exists():
        check(json.loads(report.read_bytes())==result,'snapshot changed')
    else:
        with report.open('x') as f:
            json.dump(result,f,indent=2,sort_keys=True)
    print(result['scenes'],sha(report.read_bytes()))

if __name__=='__main__':main()

