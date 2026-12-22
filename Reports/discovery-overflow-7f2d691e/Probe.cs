using System;
using System.Linq;
using System.IO;
using System.Text.Json;
using MagicMR;
using Perception;
class Probe {
 static void Check(bool ok,string message) { if(!ok) throw new Exception(message); }
 static void Boundaries(DetectionFrameMessage src) {
  DiscoverySelection policy=null;
  string id=src.detections[0].instance_id;
  long frame=0;
  void Send(float time,float score,string source="A",string target=null,int shift=0,string scope="session:left:temporal_iou") {
   var pot=new DetectionMessage {instance_id=target??id,target_scene="plant",class_name="PottedPlant",
    track_scope=scope,x1=10+shift,y1=20,x2=110+shift,y2=120,confidence=score};
   policy.Update(new DetectionFrameMessage {width=640,height=480,frame_id=++frame,scene="discovery",
    status="OK",weights=source,detections=score<0?Array.Empty<DetectionMessage>():new[]{pot}},time,false);
  }
  void Start(){policy=new DiscoverySelection();Send(0,.8f);}
  void Empty(float t){Check(policy.Choose(id,t,false)==null && policy.Candidates.Count==0,"stale button "+t);}
  void Error(float t,string source=null,long? number=null,string status="Detector unavailable") {
   policy.Update(new DetectionFrameMessage {width=640,height=480,frame_id=number??++frame,scene="discovery",
     status=status,weights=source,detections=Array.Empty<DetectionMessage>()},t,false);
  }
  Start();Error(.1f);Empty(.1f);Send(.2f,.55f);Empty(.2f);
  Send(.3f,.8f);Check(policy.Choose(id,.3f,false)=="plant","manual recovery");
  Start();Send(.1f,.85f,"B","other");Error(.2f,"A");
  Check(policy.Candidates.Count==1 && policy.Candidates[0].instance_id=="other","foreign source lost");
  Check(policy.Choose(id,.2f,false)==null,"failed source selectable");
  Start();Send(.1f,.85f,"B","other");Error(.2f,status:"");Empty(.2f);
  Start();Error(.1f,number:frame-1);Check(policy.Candidates.Count==1,"stale failure withdrew current candidate");
  Error(.2f);frame--;Send(.3f,.8f);Empty(.3f);
  Start();Send(.45f,.8f);Error(.6f);Send(.95f,.8f);
  Check(policy.LockedId==null,"automatic evidence crossed failure");
  Send(1.4f,.8f);Send(1.85f,.8f);Check(policy.LockedId==id,"automatic recovery");
  Start();policy.Choose(id,0,false);Error(.3f);
  Check(policy.LockedId==id && policy.Candidates.Count==0,"selection not preserved");
  policy.Tick(2.1f,false);Check(policy.LockedId==null,"failure prolonged lock");
  Start();Send(.2f,.55f);Check(policy.Choose(id,.21f,false)=="plant","weak continuity");
  Start();Send(.2f,-1);Empty(.2f);Send(.4f,.6f);Empty(.4f);
  Start();Send(.2f,.55f,target:"new");Empty(.2f);
  Start();Send(.2f,.55f,shift:50);Empty(.2f);
  Start();Send(.2f,.55f,scope:"unknown");Empty(.2f);
  Start();Send(.2f,.49f);Empty(.2f);
  Start();Send(.71f,.55f);Empty(.71f);
  Start();Send(.2f,.55f);Empty(1);
  Start();for(int n=1;n<=5;n++)Send(.5f*n,.55f);
  policy.Tick(2.9f,false);Check(policy.Candidates.Count==1,"inter-frame dropout");
  Empty(3.21f);
  Start();for(int n=1;n<=5;n++)Send(.5f*n,.55f);
  Send(2.9f,-1);Empty(2.9f);
  Start();for(int n=1;n<=5;n++)Send(.5f*n,.55f);
  Send(2.9f,.55f);Empty(2.9f);
  Start();Send(.2f,.55f,"B");Send(.3f,-1);Empty(.3f);
  Start();policy.Return(.1f);Send(.3f,.55f);Check(policy.Candidates.Count==0,"reset");
  Start();for(int n=1;n<=6;n++)Send(.5f*n,.55f);Empty(3);Check(policy.LockedId==null,"weak automatic selection");
  Start();Send(.5f,.8f);Send(1,.8f);Check(policy.LockedId==id,"strong automatic selection");
  Start();policy.Choose(id,0,false);for(int n=1;n<=5;n++)Send(.45f*n,.55f);
  Check(policy.LockedId==null,"weak observation extended lock without depth");
 }
 static void Overflow() {
  var s=new DiscoveryButtonSlots();
  var all=Enumerable.Range(0,12).Select(i=>new DetectionMessage{instance_id="id"+i}).ToList();
  var first=all.Take(8).ToList();
  s.Refresh(first,0);
  var rotated=all.Skip(8).Concat(first).ToList();
  s.Refresh(rotated,.1f);
  Check(s.Visible.SequenceEqual(first),"overflow displaced live target");
  for(int i=0;i<12;i++) {
   rotated.Add(rotated[0]);rotated.RemoveAt(0);
   s.Refresh(rotated,.2f+i*.1f);
   Check(s.Visible.SequenceEqual(first),"rotation");
  }
  rotated.Remove(all[3]);
  s.Refresh(rotated,1.4f);
  Check(s.Visible[3]==null && s.Visible.Count(d=>d!=null)==7,"withdraw immediately");
  s.Refresh(rotated,1.95f);
  Check(s.Visible[3]==null,"guard pinch");
  s.Refresh(rotated,2.05f);
  Check(s.Visible[3]==all[8] && s.Visible.Distinct().Count()==8,"backfill");
  var replacement=new DetectionMessage{instance_id="id8",confidence=.73f};
  rotated.Remove(all[8]);rotated.Add(replacement);
  s.Refresh(rotated,2.1f);
  Check(s.Visible[3]==replacement,"live score");
  s.Reset();s.Refresh(rotated,2.2f);
  Check(s.Visible.SequenceEqual(rotated.Take(8)),"reset");
 }
 static void Main(string[] args) {
  Overflow();
  using var doc=JsonDocument.Parse(File.ReadAllBytes(args[0]));
  var options=new JsonSerializerOptions { IncludeFields=true };
  var frames=doc.RootElement.EnumerateArray().Select(x=>x.GetProperty("reply").Deserialize<DetectionFrameMessage>(options)).ToArray();
  Check(frames.Length==80,"frame count");
  Boundaries(frames[1]);
  var open=new DiscoverySelection();
  var locked=new DiscoverySelection();
  var slots=new DiscoveryButtonSlots();
  string chosen=null;
  var bad=frames.Where(f=>f.detections.Length==3).Select(f=>f.detections.OrderBy(d=>d.centerX).ElementAt(1).instance_id).ToHashSet();
  Check(bad.Count==2,"aggregate IDs");
  int count=0;
  foreach(var f in frames){
   float t=(f.timestamp-frames[0].timestamp)*.001f;
   long i=f.frame_id;
   Check(open.Update(f,t,false)==null && open.LockedId==null,"unexpected automatic choice");
   slots.Refresh(open.Candidates,t);
   Check(!open.Candidates.Any(d=>bad.Contains(d.instance_id)) && !slots.Visible.Any(d=>d!=null && bad.Contains(d.instance_id)),"aggregate visible");
   foreach(string id in bad) Check(open.Choose(id,t,false)==null,"aggregate selected");
   locked.Update(f,t,false);
   if(i==2 || i==62){
    Check(locked.LockedId==null,"old lock");
    chosen=f.detections.OrderBy(d=>d.centerX).Last().instance_id;
    Check(locked.Choose(chosen,t,false)=="plant","manual choice");
   }
   // Synthetic positive depth only for the previously selected right pot.
   foreach(var d in f.detections.Where(d=>d.instance_id==chosen))locked.ConfirmSelectedDepth(f,d,t);
   if(i>=2 && i<=23 || i>=62)Check(locked.LockedId==chosen,"lock dropped");
   if(i>=56 && i<62)Check(locked.LockedId==null,"stale target");
   if(f.detections.Length==3){
    var mid=f.detections.OrderBy(d=>d.centerX).ElementAt(1);
    Check(DiscoverySelection.ValidCandidate(mid,f.width,f.height) && mid.confidence<open.minimumConfidence,"unexpected rejection reason");

    // Positive control on a separate copy. Test that rejection really depends on score.
    var copy=JsonSerializer.Deserialize<DetectionFrameMessage>(JsonSerializer.Serialize(f,options),options);
    var control=new DiscoverySelection();
    copy.detections.Single(d=>d.instance_id==mid.instance_id).confidence=control.minimumConfidence;
    control.Update(copy,t,false);
    Check(control.Choose(mid.instance_id,t,false)=="plant","threshold control");
    count++;
   }
   if(i%2==0){
    int expected=i>=6 && i<=22 || i>=62?2:1;
    Check(open.Candidates.Count==expected && slots.Visible.Count(d=>d!=null)==expected,"button count "+i);
    if(i>=24 && i<62) Check(open.Candidates[0].centerX<390,"occluded or unconfirmed right target");
   }
   Console.WriteLine($"{i} {f.detections.Length} {open.Candidates.Count} {Array.FindIndex(slots.Visible,d=>d!=null)} {locked.LockedId??"-"}");
  }
  Check(count==5,"missing triples");
 }
}
