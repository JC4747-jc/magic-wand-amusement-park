"""Derive an isolated Unity probe from the checked-in room recovery fixture."""
from pathlib import Path
import subprocess
d=Path(__file__).resolve().parent
base='d4d0556fab2b47ec6dfb527d92a7588b9ea94582'
def prior(name):
    return subprocess.check_output(['git','show',base+':Reports/room-loss-20261221/'+name]).decode().replace('\r\n','\n').replace('room-loss-20261221',d.name).replace('bf3109c46d70e065b5f7bd661284091e463419f2',base)
for file in ['live.py','run.ps1']:
    (d/file).write_bytes(prior(file).encode())
s=prior('Side.cs.txt')
s=s.replace('    static bool interruptNext;', '''    static bool interruptNext, secondRelease;
    static Vector3 originalWall;''')
a=s.index('            Require(target.tracked && target.RoomLampRequested')
b=s.index('            var gesture=',a)
s=s[:a]+'''            var airborne=target.GetComponent<RoomPhotoTransfer>();
            Require(target.tracked && target.RoomWindowRequested && target.confirmedPlane &&
                airborne.Stage=="release" && airborne.LiveParticles>0,"Missed outbound flight");
            transitions.Add(FormattableString.Invariant($"Outbound {airborne.Elapsed:F3} {airborne.LiveParticles}"));
            originalWall=wallWindowPosition;
'''+s[b:]
s=s.replace('cleared active hand, plane and four effects','cleared hand, plane and outbound particles')
s=s.replace('anchor - right*.32f','anchor + right*(recoveryCasting?.22f:-.32f)')
s=s.replace('            Capture("passthrough-idle.png");','            if(!recoveryCasting)Capture("passthrough-idle.png");')
a=s.index('        if(recastStage==0 && FromBridge && !Plant && !Variants && target && (spellIndex==2')
b=s.index('        nextHand = now + HandStep;',a)
s=s[:a]+'''        if(spellIndex==2 && target){
            var flight=target.GetComponent<RoomPhotoTransfer>();
            if(flight.Stage=="release" && flight.Elapsed>=1.16f){
                if(!recoveryCasting && !interruptNext){
                    CaptureRainView("loss-active.png",-1);
                    interruptNext=true;
                }
                else if(recoveryCasting && !secondRelease){
                    Require(flight.LiveParticles>0,"No fresh particles");
                    secondRelease=true;
                    transitions.Add(FormattableString.Invariant($"NewFlight {flight.Elapsed:F3} {flight.LiveParticles}"));
                    CaptureRainView("new-release.png",-1);
                }
            }
        }
'''+s[b:]
a=s.index('        if(!recoveryCasting)CheckRainCleared();')
b=s.index('    // Only after the tracked cast.',a)
s=s[:a]+'''        CheckRainCleared();
        if(!recoveryCasting){
            var visual=target.GetComponent<RoomMagicVisual>();
            Require(!target.RoomWindowRequested && !target.RoomWindowWallPlaced && !target.RoomLampRequested &&
                !target.confirmedPlane && target.RoomStyle==0 && !visual.PhotoTransfer.Running &&
                visual.PhotoTransfer.LiveParticles==0 && visual.WindowProgress<.001f,"Old effects revived");
            if(roomDetectionPanel.activeInHierarchy){MaintainHand(now);return;}
            Require(!controller.Dispatch(ParkAction.Awaken,anchor,true) && !target.RoomWindowRequested &&
                controller.InteractionStatus.Contains("Place window"),"B bypassed fresh placement");
            transitions.Add($"Restored Room {target.instanceId} after {restoredReplies} acknowledged replies; B still required wall placement.");
            recoveryCasting=true;
            Require(controller.RequestManualPlane() &&
                controller.ConfirmManualPlane(target.visual.TransformPoint(Vector3.up*.9f),true),"New ceiling failed");
            CalibrateRoomWall();
            float shift=Vector3.Distance(wallWindowPosition,originalWall);
            Require(Mathf.Abs(shift-.54f)<.001f,"Wrong wall displacement");
            transitions.Add(FormattableString.Invariant($"NewWall {shift:F4}"));
            spellIndex=1;
            return;
        }
        if(handTrace!=null){AdvanceHand(now);return;}
        if(spellIndex==1 && now>=readyAt){StartSpell(now);return;}
        MaintainHand(now);
        if(spellIndex!=2 || now<readyAt || target.Busy)return;
        var room=target.GetComponent<RoomMagicVisual>();
        Require(secondRelease && room.Window.position==wallWindowPosition && room.Window.rotation==wallWindowRotation &&
            target.RoomWindowRequested && room.WindowProgress>.99f && room.LandscapeRenderer.gameObject.activeInHierarchy &&
            room.LandscapeRenderer.enabled && !room.PhotoTransfer.Running && room.PhotoTransfer.LiveParticles==0 &&
            !target.RoomLampRequested && target.RoomStyle==0,"Fresh transfer did not settle on new marks");
        CaptureRainView("loss-recast.png",-1);
        transitions.Add("Fresh B completed on shifted wall without A/C/D or residual particles.");
        Finish(0,"PASS: saved BridgeStereoFusion sent live Room PICF, interrupted Room B release, rejected stale location, re-marked wall and completed fresh B.");
    }

'''+s[b:]
(d/'Side.cs.txt').write_bytes(s.encode())
v=prior('verify.py').replace("['loss-active','loss-cleared','loss-recast']","['loss-active','loss-cleared','new-release','loss-recast']").replace('1020,320*((len(names)+2)//3)','1280,320').replace('340*(i%3)+(340-im.width)//2,320*(i//3)','320*i,0')
a=v.index('markers+=')
b=v.index('for marker in markers',a)
v=v[:a]+"""markers+=['Outbound ','cleared hand, plane and outbound particles','B still required wall placement','NewWall 0.5400','NewFlight ','Fresh B completed']
"""+v[b:]
v=v.replace('actions==[A,B,C,D,A]','actions==[A,B,B]')
(d/'verify.py').write_bytes(v.encode())
