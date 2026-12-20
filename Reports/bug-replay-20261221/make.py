from pathlib import Path as P
import json,hashlib,subprocess
d=P(__file__).resolve().parent
parent='0adb08004626c714aaadb32949078ad0083f2263'
def original(path):
 raw=P(path).read_bytes()
 assert raw==subprocess.check_output(['git','show',parent+':'+path])
 return raw.decode('utf-8-sig').replace('\r\n','\n')
s=original('Assets/Editor/HciBugOutcomeChecks.cs')
p=original('Reports/scene-map-20261220/run.ps1')
p=p[:p.index('[ValidateSet')]+'[string]$Tag="a")\n$Check="BugReward"\n$folder="hci-bug-outcome"\n'+p[p.index('$ErrorActionPreference'):]
p=p[:p.index("if($Check -eq 'BridgeRoutes')")]+"""$test='Assets/Editor/HciBugOutcomeChecks.cs'
$extras[$test]=Join-Path $PSScriptRoot 'Replay.cs.txt'
($frozen|Where-Object path -eq $test).sha256=(Get-FileHash $extras[$test]).Hash.ToLowerInvariant()
"""+p[p.index('$allowed='):]
p=p.replace('scene-map-20261220-$Check-v5','bug-replay-20261221-$Tag').replace('Tools/run_room_magic_review_bounded.ps1','Reports/bugs-current-20261220/bounded.ps1')
(d/'run.ps1').write_text(p,encoding='utf8')
rows=json.loads(original('Reports/bugs-picf-20261220/results-r3.json'))['rows']
pics=[]
for i in [17,12]:
 a=rows[i-1].copy()
 path=P('D:/MagicMRTraining/yolo-cuda-20261118/datasets/six-candidate-dc27bb2691f4/bugs/valid/images')/a['image']
 assert hashlib.sha256(path.read_bytes()).hexdigest()==a['sha256']
 assert a['model_validation']=='UNVALIDATED' and len(a['detections'])==1 and a['width']==640 and a['height']==480
 pics.append('Load("'+path.as_posix()+'","'+a['detections'][0]['instance_id']+'",@'+json.dumps(json.dumps({k:a[k] for k in ['scene','status','detections','width','height','model_validation','weights_sha256']})).replace('\\"','""')+');')
s=s[:s.index('    static void BeginObservation()')]+r'''
    static string raw,id;
    static long serial;
    static float last;
    static void Set(string key,object value) => typeof(Perception.ParkStereoReceiver).GetField(key,System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).SetValue(controller.receiver,value);
    static void Supply(){
        last=Time.unscaledTime;
        long n=++serial;
        Set("expected",n); Set("waiting",true);Set("capturedAt",Time.realtimeSinceStartup);Set("headTracked",true);Set("capturePoseValid",true);
        controller.receiver.Receive("{\"frame_id\":"+n+",\"timestamp\":"+n+","+raw.Substring(1));
        Require(controller.receiver.Status.StartsWith("TRANSLATION_ONLY: UNVALIDATED"),controller.receiver.Status);
    }
    static void Load(string path,string key,string data){
        id=key;raw=data;
        var tex=new Texture2D(2,2);Require(tex.LoadImage(File.ReadAllBytes(path)),"bad photo");
        var pixels=tex.GetPixels32();UnityEngine.Object.Destroy(tex);
        var l=new byte[640*480];var r=new byte[l.Length];
        for(int y=0;y<480;y++)for(int x=0;x<640;x++){
            var c=pixels[(controller.receiver.sender.FlipVerticallyBeforeEncode?479-y:y)*640+x];
            l[y*640+x]=(byte)((c.r*3+c.g*6+c.b)/10);
            if(x>=40)r[y*640+x-40]=l[y*640+x];
        }
        Set("left",l);Set("right",r);Set("intrinsics",new Vector4(500,500,320,240));Set("baseline",.064f);
        var cam=Camera.main.transform;
        Set("capturePose",new Pose(cam.position,cam.rotation*Quaternion.Euler(0,180,0)));Set("cameraPose",Pose.identity);
        Supply();Supply();
        actor=GameObject.Find("Anchor_"+id).GetComponent<ParkActor>();
        Require(!actor.tracked&&!controller.selected,"early track");
        Supply();anchor=actor.transform.position;
        Require(actor.tracked&&!actor.virtualTarget&&!controller.selected&&actor.species==Species,"bad tracking");
        var v=anchor-Vector3.forward*.09f;
        var pinch=TabletopHandSample.Create(Time.unscaledTime,v-Vector3.up*.03f,v,v+Vector3.right*.02f,v-Vector3.forward*.04f,new Vector4(.95f,.55f,.55f,.55f),Vector3.right,.02f);
        Require(controller.ProcessHandSample(pinch,true)==EditDimension.None&&controller.selected==actor,"pinch failed");
        results.Add(Species+" "+id+" selected "+controller.receiver.Status+" "+anchor);
    }
'''+s[s.index('    static void Tick()'):]
s=s[:s.index('                    BeginObservation();')]+'''                }
'''+s[s.index('                new GameObject("Synthetic insect hand'):]
s=s.replace('controller.simulation=true;controller.ResetScene();controller.SpawnVirtual(Species);','controller.receiver.enabled=false;controller.simulation=false;controller.ResetScene();if(species==0)'+pics[0]+'else '+pics[1])
s=s.replace('if(controller&&Time.unscaledTime>=sampleAt)','if(controller&&phase>=2&&phase<9&&Time.unscaledTime-last>.08f)Supply();\n            if(controller&&Time.unscaledTime>=sampleAt)')
s=s.replace('shape=="fist"?','shape=="point"?new Vector4(.95f,.55f,.55f,.55f):shape=="fist"?')
s=s.replace('else if(dimension==EditDimension.Rule)', 'else if(dimension==EditDimension.Agency){for(int n=0;n<=32;n++){float a=n/32f*Mathf.PI*2;trace.Add(Frame("point",.08f,new Vector3(Mathf.Cos(a),Mathf.Sin(a),0)*.04f));}}\n        else if(dimension==EditDimension.Rule)')
s=s.replace('FrameCamera();Capture("00-before-C");StartC(5);','FrameCamera();Capture("00-before-C");Cast(EditDimension.Agency);Later(20,0);}\n            else if(phase==20){Supply();if(trace!=null)return;Require(actor.Busy,"B motion missing");Later(21,.32);}\n            else if(phase==21){Supply();Require(actor.Busy,"dance interrupted");Capture("dance");Later(22,0);}\n            else if(phase==22){Supply();if(actor.Busy)return;StartC(5);')
s=s[:s.index('                Require(actor.VirtualScore==0&&rig.Skin.enabled&&(rig.transform')]+'''                Require(actor.VirtualScore==0&&rig.Skin.enabled&&Style()>1.99f,"Undo failed");Capture("03-Undo-restored");
                results.Add(Species+" ABCD, 16 coins, duplicate denied, Undo, serial="+serial);
'''+s[s.index('                trace=null;holdValid=watchC=watchD=false;'):]
s=s.replace('interrupted tracking loss, recovery held-input/new action, bounded pool and cleanup','B circle, recorded YOLO detections with synthetic depth and repeated frames, cleanup')
s=s.replace('Virtual targets and synthetic tracking loss','Replayed detector, synthetic stereo and hand poses')
(d/'Replay.cs.txt').write_text(s,encoding='utf8')

s=s.replace('controller.receiver.', '((Perception.ParkStereoReceiver)controller.receiver).')
(d/'Replay.cs.txt').write_text(s,encoding='utf8')
s=s.replace('Supply();anchor=actor.transform.position;', 'Supply();anchor=actor.transform.position;anchorRotation=actor.transform.rotation;')
s=s.replace('phase>=2&&phase<9','phase>=2&&phase<=22&&phase!=15').replace('Later(2,.6);','Later(2,.15);')
s=s.replace('Effect moved recognition anchor"','Effect moved recognition anchor "+error+" phase "+phase')
(d/'Replay.cs.txt').write_text(s,encoding='utf8')
s=s.replace('Quaternion.Angle(actor.visual.localRotation,Quaternion.identity)<.1f','Vector3.Angle(actor.visual.localRotation*Vector3.forward,Vector3.forward)<.1f&&Quaternion.Angle(actor.visual.localRotation,Quaternion.identity)<=1.81f')
s=s.replace('if(watchC){travel+=Quaternion.Angle(previousRotation,actor.visual.localRotation);','if(watchC){travel+=Vector3.Angle(previousRotation*Vector3.forward,actor.visual.localRotation*Vector3.forward);')
s=s.replace('if(!actor||observedFrame','if(actor&&phase==21&&actor.Busy)results.Add(Species+" dance "+Time.frameCount+" "+actor.visual.localPosition.x);\n            if(!actor||observedFrame')
s=s.replace('phase==21&&actor.Busy','(phase==21||phase==22)&&actor.Busy')
(d/'Replay.cs.txt').write_text(s,encoding='utf8')
dance=p[:p.index("$test=")]+p[p.index("$allowed="):]
(d/'dance.ps1').write_text(dance.replace('BugReward','BugDance').replace('hci-bug-outcome','hci-bug-dance'),encoding='utf8')

