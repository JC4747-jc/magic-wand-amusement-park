using System;
using System.Linq;
using System.Diagnostics;
using System.Text.Json;
using MagicMR;
using Perception;
class SyncProbe {
 static void Main() {
  var opt=new JsonSerializerOptions{IncludeFields=true};
  var menu=new DiscoverySelection();
  var chosen=new DiscoverySelection();
  var spatial=new DiscoverySelection();
  var slots=new DiscoveryButtonSlots();
  var clock=Stopwatch.StartNew();
  string line;
  string prior=null;
  int last=0, ticks=0, drops=0;
  while(true){
   var reader=System.Threading.Tasks.Task.Run(()=>Console.ReadLine());
   while(!reader.Wait(16)){
    float t=(float)clock.Elapsed.TotalSeconds;
    var count=menu.Candidates.Count;
    menu.Tick(t,false);
    chosen.Tick(t,false);
    spatial.Tick(t,false);
    slots.Refresh(menu.Candidates,t);
    if(count>menu.Candidates.Count)drops++;
    ticks++;
   }
   line=reader.Result;
   if(line==null)break;
   var f=JsonSerializer.Deserialize<DetectionFrameMessage>(line,opt);
   float now=(float)clock.Elapsed.TotalSeconds;
   if(f.frame_id!=++last || menu.Update(f,now,false)!=null)throw new Exception("ordering or automatic route");
   slots.Refresh(menu.Candidates,now);
   chosen.Update(f,now,false);
   spatial.Update(f,now,false);
   if(last==2){
    var right=f.detections.OrderByDescending(x=>x.centerX).First();
    prior=right.instance_id;
    if(spatial.LockedId!=null || spatial.Choose(right.instance_id,now,false)!="plant" || chosen.LockedId!=null || chosen.Choose(right.instance_id,now,false)!="plant")throw new Exception("choice failed");
   }
   foreach(var d in f.detections.Where(d=>d.instance_id==spatial.LockedId))spatial.ConfirmSelectedDepth(f,d,now);
   if(f.status!="OK" && (slots.Visible.Any(x=>x!=null) || menu.Choose(prior,now,false)!=null))throw new Exception("stale candidate");
   if(last==22) {
    var recovered=menu.Candidates.Single();
    if(menu.Choose(recovered.instance_id,now,false)!="plant")throw new Exception("cannot reselect");
   }
   Console.WriteLine(JsonSerializer.Serialize(new {last,now,reselected=menu.LockedId,ticks,drops,active=slots.Visible.Select(x=>x?.instance_id),selected=chosen.LockedId,simulatedDepth=spatial.LockedId}));
  }
  if(last!=22)throw new Exception("missing frames");
 }
}
