param([switch]$Before,[string]$fixture='D:/MagicMRSourceCandidate/20261120/.codex-tmp/park-plant-chain-fixture')
$ErrorActionPreference='Stop'
$root=Split-Path (Split-Path $PSScriptRoot)
$inputs=Get-Content "$root/Reports/bridge-live-plant-20261123-v2/editor-input.json" -Raw | ConvertFrom-Json
foreach($file in $inputs.fixtureFiles){
 if($file.path -in @('input.json','left.gray','right.gray') -and (Get-FileHash "$fixture/$($file.path)").Hash -ne $file.sha256){throw 'Fixture drift'}
}
$config=Get-Content "$fixture/input.json" -Raw | ConvertFrom-Json
$source=Get-Content "$root/Assets/Scripts/Perception/Stereo/StereoPatchMatcher.cs" -Raw
$shift=Get-Content "$root/Reports/plant-shift-2b9216bb/Shift.cs.txt" -Raw
$translate=$shift.Substring($shift.IndexOf('    static void TranslateFrame'),$shift.IndexOf('    static void PumpLiveRecognition')-$shift.IndexOf('    static void TranslateFrame'))
Add-Type -TypeDefinition ($source+"`npublic static class Probe {`n"+$translate+@"
    static byte[] l=new byte[640*480], r=new byte[640*480];
    public static void Load(byte[] a, byte[] b,int dx){
        TranslateFrame(a,l,dx,8,1);
        TranslateFrame(b,r,dx,8,1);
    }
    public static StereoPatchMatcher.Estimate Match(float x1,float y1,float x2,float y2,float fx,float baseline){
        int sx=Math.Min(24,(int)Math.Floor((x2-x1)*.3f)-5),sy=Math.Min(16,(int)Math.Floor((y2-y1)*.3f)-4);
        int u=(int)Math.Round((x1+x2)*.5f),v=(int)Math.Round((y1+y2)*.5f);
        return StereoPatchMatcher.EstimateDepth(l,r,640,480,u,v,fx,baseline,sx,sy);
    }
}
"@)
$left=[IO.File]::ReadAllBytes("$fixture/left.gray")
$right=[IO.File]::ReadAllBytes("$fixture/right.gray")
$rows=foreach($line in Get-Content "$root/Reports/plant-shift-2b9216bb/live-picf-replies.jsonl"){
 $f=$line | ConvertFrom-Json
 $phase=([int]$f.frame_id-1)%10
 [Probe]::Load($left,$right,(4*[Math]::Min($phase,10-$phase)))
 foreach($d in $f.detections){
  $e=[Probe]::Match($d.x1,$d.y1,$d.x2,$d.y2,$config.intrinsics[0],$config.baselineMetres)
  $ok=$e.valid -and $e.acceptedSamples -ge 5 -and $e.confidence -ge .04 -and $e.depthMeters -ge .2 -and $e.depthMeters -le 3
  [pscustomobject]@{frame=$f.frame_id;id=$d.instance_id;samples=$e.acceptedSamples;valid=$e.valid;confidence=$e.confidence;metres=$e.depthMeters;pass=$ok;u=[Math]::Round(($d.x1+$d.x2)/2);v=[Math]::Round(($d.y1+$d.y2)/2);ms=$f.timestamp;reason=$e.reason}
 }
}
$rows | Export-Csv "$PSScriptRoot/depth.csv"
if($rows.Count -ne 385 -or @($rows | Where-Object {!$_.pass}).Count -ne 0){throw 'Depth coverage drift'}
$controller=Get-Content "$root/Assets/Scripts/MagicMR/ParkController.cs" -Raw
if($Before){$controller=(git -C $root show 0c2f5f596f4f7503c87c87a3bd8f685eb664591e:Assets/Scripts/MagicMR/ParkController.cs) -join "`n"}
$observe=$controller.Substring($controller.IndexOf('        public void ObserveFrame('),$controller.IndexOf('        public ParkActor PhysicalPetForHead')-$controller.IndexOf('        public void ObserveFrame('))
$lose=$controller.Substring($controller.IndexOf('        void LoseObservation('),$controller.IndexOf('        // A neighboring tree')-$controller.IndexOf('        void LoseObservation('))
$end=''
if($controller.Contains('public void EndPlantFrame(')){
 $lose=$lose.Substring(0,$lose.IndexOf("        // An intermittent"))
 $end=$controller.Substring($controller.IndexOf('        public void EndPlantFrame('),$controller.IndexOf('        // A neighboring tree')-$controller.IndexOf('        public void EndPlantFrame('))
 $end+="public void Finish(HashSet<string> ids){EndPlantFrame(ids);}"
}else{$end='public void Finish(HashSet<string> ids){}'}
Add-Type -TypeDefinition ("using System; using System.Collections.Generic;`n"+@"
public class Streak {
    public struct Vector3 {
        public float x,y,z;
        public static float Distance(Vector3 a,Vector3 b)=>(float)Math.Sqrt(Math.Pow(a.x-b.x,2)+Math.Pow(a.y-b.y,2)+Math.Pow(a.z-b.z,2));
        public static Vector3 Lerp(Vector3 a,Vector3 b,float t)=>new Vector3{x=a.x+t*(b.x-a.x),y=a.y+t*(b.y-a.y),z=a.z+t*(b.z-a.z)};
    }
    public class ParkHandEvidence { public struct SourceFrame{} }
    public class ParkActor {
        public string instanceId; public bool tracked,virtualTarget; public Vector3 position; public ParkActor transform=>this;
        public void SetHighlighted(bool v){} public void SetTracked(bool v){tracked=v;}
        public ParkHandEvidence.SourceFrame latestSource;
    }
    enum ParkScenario {Tree,Plant}
    ParkScenario scenario=ParkScenario.Plant;
    public float unscaledTime; Streak Time=>this;
    static class Mathf{public static float Exp(float x)=>(float)Math.Exp(x);public static float Max(float a,float b)=>Math.Max(a,b);}
    public bool simulation,waitForPinchRelease;
    public string recognitionLock,status;
    public int maxInstances=8;
    public float lostAfter=.65f;
    public ParkActor selected;
    public Dictionary<string,ParkActor> actors=new Dictionary<string,ParkActor>();
    public Dictionary<string,int> confirmations=new Dictionary<string,int>();
    Dictionary<string,float> seen=new Dictionary<string,float>();
    Dictionary<string,Vector3> pendingTreePoints=new Dictionary<string,Vector3>();
    bool Allows(string c)=>true;
    void ReleaseSurface(ParkActor a){} void ResetHandState(bool b){}
    ParkActor Create(string id,string cls,Vector3 point,bool v){
        var a=new ParkActor{instanceId=id,position=point}; actors.Add(id,a);seen[id]=unscaledTime;confirmations[id]=0;return a;
    }
    public void Add(string id,float x,float y,float z){
        ObserveFrame(id,"PottedPlant",new Vector3{x=x,y=y,z=z},default);
    }
$observe
$lose
$end
}
"@)

foreach($step in 0,150,100,80){
 $s=[Streak]::new()
 $votes=0
 $active=@()
 $lost=0
 foreach($g in ($rows | Group-Object frame)){
  $n=[int]$g.Name
  $s.unscaledTime=if($step){($n-1)*$step/1000}else{($g.Group[0].ms-$rows[0].ms)/1000}
  $ids=[Collections.Generic.HashSet[string]]::new()
  foreach($r in $g.Group){
   if(!$r.pass){continue}
   $null=$ids.Add($r.id)
   $s.Add($r.id,(($r.u-319.5)*$r.metres/$config.intrinsics[0]),(($r.v-239.5)*$r.metres/$config.intrinsics[1]),$r.metres)
   if($r.id.EndsWith(':3')){
    $votes=[Math]::Max($votes,$s.confirmations[$r.id])
    if($s.actors[$r.id].tracked){$active+=$n}
   }elseif($n -ge 3 -and !$s.actors[$r.id].tracked){$lost++}
  }
  $s.Finish($ids)
 }
 $expectedVotes=if(!$Before){1}elseif($step -in 80,100){3}else{2}
 $expectedActive=if($expectedVotes -eq 3){33}else{0}
 $expectedLost=if($step){0}else{4}
 if($votes -ne $expectedVotes -or $active.Count -ne $expectedActive -or $lost -ne $expectedLost){throw "Unexpected streak at $step ms"}
 "stepMs=$step maxVotes=$votes thirdTrackedObservations=$($active.Count) first=$($active[0]) missingRealObservationsAfterWarmup=$lost"
}

$s=[Streak]::new()
$ids=[Collections.Generic.HashSet[string]]::new()
foreach($i in 1..3){$null=$ids.Add("$i")}
foreach($n in 1..3){
 $s.unscaledTime=$n*.1
 foreach($id in $ids){$s.Add($id,[float]$id,0,1)}
 $s.Finish($ids)
 if($s.actors['3'].tracked -ne ($n -eq 3)){throw 'Acquisition'}
}
$null=$ids.Remove('3')
$s.Finish($ids)
if(!$s.actors['3'].tracked){throw 'Grace lost'}
$s.unscaledTime=1.1
$s.Add('3',3,0,1)
if($s.actors['3'].tracked){throw 'Expired track'}
$s.Finish($ids)
if(!$Before -and $s.confirmations['3'] -ne 0){throw 'Broken streak not reset'}
'Three stable IDs, short miss and expiry passed'
