param([switch]$Baseline)
$ErrorActionPreference='Stop'
$root=Split-Path (Split-Path $PSScriptRoot)
$p="$root/Assets/Scripts/Perception"
$dto=(Get-Content "$p/DetectionMessage.cs" -Raw).Replace('using System;','')
$selection=Get-Content "$p/DiscoverySelection.cs" -Raw
if($Baseline){$selection=(git show 7ee67d24a5ad15bde196db7e125615c7b85bc004:Assets/Scripts/Perception/DiscoverySelection.cs) -join "`n"}

Add-Type -TypeDefinition "using System;`n$selection`n$dto"
$label=if($Baseline){'baseline'}else{'result'}
$meta=Get-Content "$PSScriptRoot/$label-inputs.json" -Raw|ConvertFrom-Json -AsHashtable
foreach($item in $meta.files.GetEnumerator()){
 if($Baseline -and $item.Key.EndsWith("DiscoverySelection.cs")){continue}
 if((Get-FileHash (Join-Path $root $item.Key)).Hash -ne $item.Value){throw "Input drift $($item.Key)"}
}
$rows=Get-Content "$root/Reports/plant-mask-201a5ac5/boxes.json" -Raw|ConvertFrom-Json
$old=($rows[1].boxes|Sort-Object centerX)[-1].instance_id
$new=($rows[71].boxes|Sort-Object centerX)[-1].instance_id
if(!$old -or !$new -or $old -eq $new){throw 'Missing identity change'}
$results=foreach($case in 'manual','auto','busy','noDepth','delayId','delaySlot'){
 $s=[MagicMR.DiscoverySelection]::new()
 if(!$Baseline){$layout=[Activator]::CreateInstance([MagicMR.DiscoverySelection].Assembly.GetType('MagicMR.DiscoveryButtonSlots'))}
 $s.automatic=$case -ne 'manual'
 $release=0
 $window=0
 $last=$null
 foreach($row in $rows){
  $n=$row.n
  $now=[float]($row.elapsed-$rows[0].elapsed)
  $busy=$case -eq 'busy' -and $n -ge 36 -and $n -le 54
  $f=[Perception.DetectionFrameMessage]@{frame_id=$n;scene='discovery';status='OK';width=640;height=480;weights=$row.weights;model_validation=$meta.markers[$row.weights]}
  $f.detections=@(foreach($b in $row.boxes){$d=[Perception.DetectionMessage]::new();foreach($prop in $b.psobject.Properties){$d.($prop.Name)=$prop.Value};$d})
  if(!$f.model_validation -or $s.Update($f,$now,$busy)){throw "Unrequested route $case $n"}
  if($n -eq 2 -and $s.Choose($old,$now,$busy) -ne 'plant'){throw 'Initial selection failed'}
  if($case -ne 'noDepth' -and $n -ge 8){
   foreach($d in $f.detections){if($d.instance_id -eq $s.LockedId){$s.ConfirmSelectedDepth($f,$d,$now)}}
  }
  $s.Tick($now,$busy)
  if(!$Baseline){$layout.Refresh($s.Candidates,$now)}
  if($n -ge 2 -and !$release -and !$s.LockedId){$release=$n;$at=$now}
  if($n -ge 2 -and $n -le 36 -and $s.LockedId -ne $old){throw "Early loss $case $n"}
  if($busy -and $s.LockedId -ne $old){throw "Lost while busy $n"}
  if($release -and $n -lt 74){
   if($s.LockedId -or $s.Choose($old,$now,$false)){throw "Stale lock $case $n"}
   if(($now-$at) -lt 2 -and $s.Candidates.Count -gt 0 -and $s.Choose($s.Candidates[0].instance_id,$now,$false)){throw 'Cooldown failed'}
  }
  if($n -eq 72 -and $s.Choose($new,$now,$false)){throw 'Admitted low confidence'}
  if($case.StartsWith("delay") -and $n -ge 74){
   if($n -eq 74){
    if($s.Candidates.Count -ne 1 -or $s.Candidates[0].instance_id -ne $new){throw 'Unexpected slot'}
    if(!$Baseline){
     $pos=[Array]::IndexOf($layout.Visible,$s.Candidates[0])
     if($pos -lt 0){throw 'New ID missing'}
    }
    $window=$now
   }
   if($n -eq 76 -and $s.Candidates.Count -ne 0){throw 'Expected empty slot'}
   if($n -eq 78){
    if($s.Candidates.Count -ne 1 -or $s.Candidates[0].instance_id -eq $new){throw 'Expected replacement'}
    $requested=if($case -eq 'delayId'){$new}else{$s.Candidates[0].instance_id}
    if(!$Baseline -and $case -eq 'delaySlot'){
     if($layout.Visible[$pos] -or [Array]::IndexOf($layout.Visible,$s.Candidates[0]) -lt 0){throw 'Reused slot or missing neighbour'}
     $requested=$null
    }
    $route=if($requested){$s.Choose($requested,$now,$false)}else{$null}
    $last=$now-$window
    if($case -eq 'delayId' -and ($route -or $s.LockedId)){throw 'Stale ID accepted'}
    if(!$Baseline -and $s.LockedId){throw 'Delayed click moved lock'}
    if($Baseline -and $case -eq 'delaySlot' -and ($route -ne 'plant' -or $s.LockedId -ne ($rows[1].boxes|Sort-Object centerX)[0].instance_id)){throw 'Slot risk not reproduced'}
    break
   }
   continue
  }
  if($n -eq 74){
   if($s.Choose($new,$now,$true)){throw 'Busy allowed switch'}
   if($s.Choose($new,$now,$false) -ne 'plant'){throw "Reselect failed $case $release"}
   $window=$now
  }
  if($n -ge 74 -and $s.LockedId -ne $new){throw 'Wrong pot'}
  if($window -and $new -notin $s.Candidates.instance_id){$last=$now-$window;$window=0}
 }
 if(!$release -or $release -gt 56 -or !$last){throw 'Incomplete replay'}
 [ordered]@{mode=$case;released=$release;attempt=$(if($case.StartsWith("delay")){78}else{74});seconds=$last;finalId=$s.LockedId}
}
$results|ConvertTo-Json|Set-Content "$PSScriptRoot/$label.json"
$results|ForEach-Object {Write-Host $_.mode $_.released $_.attempt $_.seconds $_.finalId}

if(!$Baseline){
 $layout.Reset()
 $items=[System.Collections.Generic.List[Perception.DetectionMessage]]::new()
 1..8|ForEach-Object {$items.Add([Perception.DetectionMessage]@{instance_id="a$_"})}
 $layout.Refresh($items,0)
 $items.Reverse()
 $layout.Refresh($items,.1)
 if(($layout.Visible.instance_id -join ',') -ne 'a1,a2,a3,a4,a5,a6,a7,a8'){throw 'Reordered'}
 $items.Clear()
 1..8|ForEach-Object {$items.Add([Perception.DetectionMessage]@{instance_id="b$_"})}
 $layout.Refresh($items,.6)
 if(($layout.Visible|Where-Object {$_}).Count){throw 'Early reuse'}
 $layout.Refresh($items,.81)
 if(($layout.Visible.instance_id -join ',') -ne 'b1,b2,b3,b4,b5,b6,b7,b8'){throw 'Slots did not recover'}
 $layout.Reset()
 if(($layout.Visible|Where-Object {$_}).Count){throw 'Reset failed'}
}
