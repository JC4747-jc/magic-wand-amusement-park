[CmdletBinding()]
param([Parameter(Mandatory)][string]$Checkout,[ValidateSet("room","plant")][string]$Mode,[switch]$Run)
$ErrorActionPreference='Stop'
$workspace=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$project='D:/MagicMRSourceCandidate/20261120'
$prior=Join-Path $workspace 'Reports/room-passthrough-20261123-v2/editor-input.json'
if($Mode -eq 'plant'){$prior=Join-Path $workspace 'Reports/bridge-live-plant-20261123-v2/editor-input.json'}
$manifest=Join-Path $workspace 'Reports/android-touch-20261221/candidate-input.json'
if((Get-FileHash $manifest).Hash -ne 'e32b3dab320738e1c527f1001577c93c7584d66ddf9a15a2c3b4e95b971fb875'){throw 'Android manifest drift'}
$input=Get-Content $manifest -Raw|ConvertFrom-Json
$fixture=Get-Content $prior -Raw | ConvertFrom-Json
foreach($file in $fixture.fixtureFiles){
    $path=Join-Path "$project/.codex-tmp/park-$Mode-chain-fixture" $file.path
    if((Get-FileHash -LiteralPath $path).Hash -ne $file.sha256){throw "Replay fixture drift: $($file.path)"}
}
$paths=@($input.payloadFiles)
$edits=@('Assets/Scripts/MagicMR/TabletopGestureRules.cs')
($paths | Where-Object {$_.path -eq $edits[0]}).sha256='236e2c2b6ceac8f9c2d8cd5a54902ed5900b1b5c88fe485fab5b4cfc6c6df263'
($paths | Where-Object {$_.path -eq 'Assets/Scripts/MagicMR/RoomMagicVisual.cs'}).sha256='9e85bb91757c1773360633397e74d2345f5e93cad4e2395e73e13ad594cbd99d'
($paths | Where-Object {$_.path -eq 'Assets/Resources/MagicMR/RoomPassthroughStyle.shader'}).sha256='e5674897fd26b8fe72b643faf78e58231365ac347cba380a95126a098dbf302c'
($paths | Where-Object {$_.path -eq 'Assets/Scripts/MagicMR/ParkController.cs'}).sha256='40fa32a66f17a17f9d5f69bc30de7ac61adcb36f8a7663eef32585687e038708'
($paths | Where-Object {$_.path -eq 'Assets/Scripts/MagicMR/ParkActor.cs'}).sha256='e8af55b9ed3d7e0609023044c5f3972d8f84b58924730d559b186faa3ce5c3a6'
$testFiles=foreach($name in 'CalibratedParkReplayChecks','CalibratedRoomMagicChainChecks','CalibratedRoomMagicVariants'){
    foreach($extension in '.cs','.cs.meta'){
        $rel="Assets/Editor/$name$extension"
        $source=if($rel -eq "Assets/Editor/CalibratedRoomMagicChainChecks.cs"){Join-Path $workspace $rel}else{Join-Path $Checkout $rel}
        @{path=$rel;sha256=(Get-FileHash -LiteralPath $source).Hash.ToLowerInvariant();source=$source}
    }
}
$frozen=@($paths)+@($testFiles | ForEach-Object {[pscustomobject]@{path=$_.path;sha256=$_.sha256}})
$allowed=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
foreach($f in $frozen){
    if($f.path -cnotmatch '^(Assets|Packages|ProjectSettings)/' -or $f.path -match '(^|/)\.\.(/|$)' -or !$allowed.Add($f.path)){
        throw "Unexpected or duplicate payload path: $($f.path)"
    }
}
foreach($actual in Get-ChildItem "$project/Assets","$project/Packages","$project/ProjectSettings" -Recurse -File){
    $rel=$actual.FullName.Substring($project.Length+1).Replace('\','/')
    if(!$allowed.Contains($rel)){throw "Unexpected fixture input: $rel"}
}
$payloadDelta=@(foreach($f in $frozen){
    $test=@($testFiles|Where-Object path -eq $f.path)
    $source=if($f.path -in $edits){"$workspace/$($f.path)"}elseif($test.Count){$test[0].source}elseif($f.path -in $input.overlayPaths){Join-Path $workspace $f.path}else{Join-Path $Checkout $f.path}
    if((Get-FileHash -LiteralPath $source).Hash -ne $f.sha256){throw "Candidate input drift: $($f.path)"}
    $dest=Join-Path $project $f.path
    $previous=if(Test-Path -LiteralPath $dest -PathType Leaf){(Get-FileHash -LiteralPath $dest).Hash.ToLowerInvariant()}
    if($previous -ne $f.sha256){[ordered]@{path=$f.path;source=$source;oldSha256=$previous;sha256=$f.sha256}}
})
"Production plus tests: $($frozen.Count). Replay fixture: $($fixture.fixtureFiles.Count). Scoped file changes: $($payloadDelta.Count)"
if(!$Run){return}
if((Get-Process Unity -ErrorAction SilentlyContinue) -or (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 6MB){throw 'Wait for native Unity resources'}
$runId=if($Mode -eq 'plant'){"room-distance-20261221-plant-$env:MAGICMR_TAG"}else{"room-distance-20261221-room-$env:MAGICMR_TAG"}
$artifacts=New-Item -ItemType Directory -Path (Join-Path $PSScriptRoot $runId)
$fixtureReceipt=Join-Path $artifacts.FullName 'source-input.json'
@{candidateRoot=$project;payloadFiles=$frozen;replayBinding=(Get-FileHash -LiteralPath $prior).Hash}|ConvertTo-Json -Depth 5|Set-Content $fixtureReceipt
$payloadDelta|ConvertTo-Json -Depth 4|Set-Content (Join-Path $artifacts.FullName 'staged-delta.json')
$output="$project/.codex-tmp/bridge-room-chain-checks"
if($Mode -eq 'plant'){$output="$project/.codex-tmp/park-plant-chain-checks"}
$previousOutput="$output-before-$runId"
$checkedOutput="$output-$runId"
if((Test-Path $previousOutput) -or (Test-Path $checkedOutput)){throw 'Preserve earlier captures'}
$backups=Join-Path $artifacts.FullName 'original'
foreach($delta in $payloadDelta){
    if($delta.oldSha256){
        $backup=Join-Path $backups $delta.path
        [void][IO.Directory]::CreateDirectory((Split-Path $backup))
        Copy-Item -LiteralPath (Join-Path $project $delta.path) -Destination $backup
        if((Get-FileHash -LiteralPath $backup).Hash -ne $delta.oldSha256){throw 'Failed backup verification'}
    }
}
$pic="$project/.codex-tmp/bridge-room-live-picf.png"
$photo="$workspace/.codex-tmp/park-public-calibrated-replay-v2-20261121/Playroom/left.png"
$expected='53c6fb4bda1c757c90610ff889ec3f0f582bce835b4eb578e24fad08350da694'
$check='BridgeRoomLivePicf'
if($Mode -eq 'plant'){
 $pic="$project/.codex-tmp/bridge-plant-live-picf.png"
 $photo="$workspace/.codex-tmp/park-plants-calibrated-20261121/Plants/left.png"
 $expected=$fixture.colorFrameSha256
 $check='BridgePlantLivePicf'
}
if((Test-Path $pic) -or (Get-FileHash $photo).Hash -ne $expected){throw 'Unexpected photo'}
if(Test-Path $output){Move-Item -LiteralPath $output -Destination $previousOutput}
try{
    Copy-Item -LiteralPath $photo -Destination $pic
    foreach($delta in $payloadDelta){
        $dest=Join-Path $project $delta.path
        [void][IO.Directory]::CreateDirectory((Split-Path $dest))
        Copy-Item -LiteralPath $delta.source -Destination $dest
    }
    & (Join-Path $workspace 'Tools/run_room_magic_review_bounded.ps1') -ProjectRoot $project -Check $check -RunId $runId -ProjectInputManifest $fixtureReceipt
}finally{
    $editing=@(Get-CimInstance Win32_Process -Filter "Name='Unity.exe'" | Where-Object {$_.CommandLine -and $_.CommandLine.Replace('\','/').Contains($project)})
    if($editing.Count){throw 'Fixture Unity still running. Restore only after it exits.'}
    foreach($delta in $payloadDelta){
        $dest=Join-Path $project $delta.path
        $current=if(Test-Path -LiteralPath $dest -PathType Leaf){(Get-FileHash -LiteralPath $dest).Hash.ToLowerInvariant()}
        if($current -eq $delta.oldSha256){continue}
        if($current -ne $delta.sha256){throw "Changed during inspection: $($delta.path)"}
        if($delta.oldSha256){
            Copy-Item -LiteralPath (Join-Path $backups $delta.path) -Destination $dest
            if((Get-FileHash -LiteralPath $dest).Hash -ne $delta.oldSha256){throw "Restoration mismatch: $($delta.path)"}
        }else{
            Remove-Item -LiteralPath $dest
        }
    }
    if((Get-FileHash $pic).Hash -eq $expected){Move-Item -LiteralPath $pic -Destination "$($artifacts.FullName)/frame.png"}
    if(Test-Path $output){Move-Item -LiteralPath $output -Destination $checkedOutput}
    if(Test-Path $previousOutput){Move-Item -LiteralPath $previousOutput -Destination $output}
    "Fixture restored. Review captures under $checkedOutput"
}


















