$ErrorActionPreference='Stop'
$root=Split-Path (Split-Path $PSScriptRoot)
$p="$root/Assets/Scripts/Perception"
$dto=(Get-Content "$p/DetectionMessage.cs" -Raw).Replace('using System;','')
$selection=Get-Content "$p/DiscoverySelection.cs" -Raw
Add-Type -TypeDefinition "using System;`n$selection`n$dto"
foreach($case in 'good','id','model','stale','scene','low','invalid','status','returned','noDepth'){
 $s=[MagicMR.DiscoverySelection]::new()
 $s.automatic=$false
 $d=[Perception.DetectionMessage]@{instance_id='A';class_name='PottedPlant';target_scene='plant';confidence=.7;x1=10;y1=30;x2=90;y2=100}
 $f=[Perception.DetectionFrameMessage]@{frame_id=1;scene='discovery';weights='plant.pt';width=640;height=480;status='OK';detections=@($d)}
 $null=$s.Update($f,0,$false)
 if($s.Choose('A',0,$false) -ne 'plant'){throw 'Missing initial choice'}
 $f.frame_id=2
 $d.confidence=.55
 $null=$s.Update($f,1,$false)
 if($s.Candidates.Count -ne 0){throw 'Low score admitted'}
 switch($case){
  id {$d.instance_id='B'}
  model {$f.weights='other.pt'}
  stale {$f.frame_id=1}
  scene {$d.target_scene='tree'}
  low {$d.confidence=.49}
  invalid {$d.x2=1}
  status {$f.status='ERROR'}
  returned {$s.Return(1)}
 }
 if($case -ne 'noDepth'){$s.ConfirmSelectedDepth($f,$d,1)}
 $s.Tick(2.1,$false)
 if(($s.LockedId -eq 'A') -ne ($case -eq 'good')){throw $case}
 $s.Tick(3.1,$false)
 if($s.LockedId){throw 'No expiry'}
 "PASS $case"
}
