using System;
using System.Linq;
using System.IO;
using System.Text.Json;
using MagicMR;
using Perception;
class Probe {
 static void Check(bool ok,string message) { if(!ok) throw new Exception(message); }
 static void Main(string[] args) {
  using var doc=JsonDocument.Parse(File.ReadAllBytes(args[0]));
  var options=new JsonSerializerOptions { IncludeFields=true };
  var frames=doc.RootElement.EnumerateArray().Select(x=>x.GetProperty("reply").Deserialize<DetectionFrameMessage>(options)).ToArray();
  Check(frames.Length==80,"frame count");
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
    Check(open.Candidates.Count==0 && slots.Visible.All(d=>d==null),"buttons");
    // Positive control on a separate copy. Test that rejection really depends on score.
    var copy=JsonSerializer.Deserialize<DetectionFrameMessage>(JsonSerializer.Serialize(f,options),options);
    var control=new DiscoverySelection();
    copy.detections.Single(d=>d.instance_id==mid.instance_id).confidence=control.minimumConfidence;
    control.Update(copy,t,false);
    Check(control.Choose(mid.instance_id,t,false)=="plant","threshold control");
    count++;
   }
   Console.WriteLine($"{i} {f.detections.Length} {open.Candidates.Count} {Array.FindIndex(slots.Visible,d=>d!=null)} {locked.LockedId??"-"}");
  }
  Check(count==5,"missing triples");
 }
}
