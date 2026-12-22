param([switch]$Before)
$ErrorActionPreference='Stop'
$root=Split-Path (Split-Path $PSScriptRoot)
$base='0507415aa83bdbb9f7b8e5de5cd155689171c9e7'
function Read-Source([string]$name){
 $rel="Assets/Scripts/Perception/$name.cs"
 if($Before){return (git -C $root show "${base}:$rel") -join "`n"}
 Get-Content "$root/$rel" -Raw
}
$receiver=Read-Source ParkStereoReceiver
$start=$receiver.IndexOf('if(!string.IsNullOrEmpty(f.status)')
$gate=$receiver.Substring($start,$receiver.IndexOf('bool located=false;',$start)-$start)
$selection=Read-Source DiscoverySelection
$dto=(Read-Source DetectionMessage).Replace('using System;','')
$policy=Read-Source RecognitionReplyPolicy
Add-Type -TypeDefinition @"
using System;
$selection
$dto
$policy
public class Probe {
 public MagicMR.DiscoverySelection discovery=new MagicMR.DiscoverySelection();
 public bool discoveryMode=true, capturePoseValid=true,headTracked=true;
 public float resultAge=.1f,maxAge=.3f;
 public string Profile="plant",Status;
 public int resets;
 Probe controller=>this;
 void RejectHead(){}
 void ExpirePhysicalTargets(){resets++;}
 public void Gate(DetectionFrameMessage f){
  Status="depth";
  $gate
 }
}
"@
$rows=Get-Content "$PSScriptRoot/frames.json" -Raw | ConvertFrom-Json -AsHashtable
foreach($session in 0,1){
 $probe=[Probe]::new()
 $sel=$probe.discovery
 $sel.automatic=$false
 $hits=0
 $best=0
 $waiting=0
 $count=0
 foreach($r in $rows | Where-Object session -eq $session){
  $f=[Perception.DetectionFrameMessage]::new()
  foreach($key in $r.reply.Keys){if($f.PSObject.Properties[$key]){$f.$key=$r.reply[$key]}}
  $t=$f.frame_id*.1
  $null=$sel.Update($f,$t,$false)
  if($f.frame_id -eq 8){
   $plant=$sel.Candidates | Sort-Object centerX -Descending | Select-Object -First 1
   $id=$plant.instance_id
   if($sel.Choose($id,$t,$false) -ne 'plant'){throw 'Manual selection failed'}
   $selected=$f
   continue
  }
  if($f.frame_id -lt 9){continue}
  if($sel.LockedId -ne $id){throw 'Lost chosen plant'}
  $probe.Gate($f)
  if($probe.Status -eq 'depth'){
   if(!($f.detections | Where-Object instance_id -eq $id)){throw 'ID absent'}
   $count++;$hits++;$best=[Math]::Max($best,$hits)
  }elseif($probe.Status -eq 'DISCOVERY: waiting for selected model'){$waiting++}
  else{$hits=0;$other=$f}
  if($f.frame_id -eq 41){$other=$f}
 }
 "session=$session resets=$($probe.resets) eligible=$count skipped=$waiting longest=$best"
 if($count -ne 17){throw 'Plant frames'}
 if($Before){
  if($probe.resets -ne 17 -or $best -ne 1){throw 'Baseline'}
  continue
 }
 if($probe.resets -ne 0 -or $waiting -ne 17 -or $best -ne 17){throw 'Regression'}
 $other.detections=$selected.detections
 $probe.Gate($other)
 if($probe.Status -eq 'depth'){throw 'Foreign detection passed'}
 $probe.headTracked=$false
 $probe.Gate($other)
 $probe.headTracked=$true
 $other.status='ERROR'
 $probe.Gate($other)
 $other.status='OK'
 $selected.detections=@()
 $probe.Gate($selected)
 if($probe.resets -ne 3){throw 'Safety paths'}
 $other.frame_id=43
 $null=$sel.Update($other,6.4,$false)
 if($sel.LockedId){throw 'Foreign ID refreshed lock'}
 $sel.ResetSession(7)
 if($sel.IsOtherSource($other)){throw 'Source not reset'}
}
$sel=[MagicMR.DiscoverySelection]::new()
$f=$other
$f.weights='plant-model'
$f.model_validation='VALIDATED'
$f.detections=@($plant)
foreach($n in 1..3){
 $f.frame_id=$n
 $route=$sel.Update($f,$n*.5,$false)
}
if($route -ne 'plant'){throw 'Automatic route'}
if($Before){return}
$f.weights='other'
if(!$sel.IsOtherSource($f)){throw 'Auto source'}
$f.weights=''
if($sel.IsOtherSource($f)){throw 'Unknown weight must not bypass checks'}
'Auto selection and missing weight fallback passed'
