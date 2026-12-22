[CmdletBinding()]
param([Parameter(Mandatory)][string]$Checkout,[switch]$Run,[ValidatePattern("^[a-z0-9]+$")][string]$Tag)
$ErrorActionPreference='Stop'
$workspace=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$project='D:/MagicMRSourceCandidate/20261120'
$prior=Join-Path $workspace 'Reports/bridge-live-plant-20261123-v2/editor-input.json'
$manifest=Join-Path $workspace 'Reports/android-instance-20261222/candidate-input.json'
if((Get-FileHash $manifest).Hash -ne '058b83472e80b20ba0f76ccfcd27837e089717ed09bd0ddf4830907622517be7'){throw 'Android manifest drift'}
$input=Get-Content $manifest -Raw|ConvertFrom-Json
$fixture=Get-Content $prior -Raw | ConvertFrom-Json
foreach($file in $fixture.fixtureFiles){
    $path=Join-Path "$project/.codex-tmp/park-plant-chain-fixture" $file.path
    if((Get-FileHash -LiteralPath $path).Hash -ne $file.sha256){throw "Replay fixture drift: $($file.path)"}
}
$paths=@($input.payloadFiles)
$item=@($paths|Where-Object path -eq 'Assets/Scripts/MagicMR/ParkController.cs')
if($item.Count -ne 1){throw 'Missing production source'}
$item[0].sha256='8845e88c06d01956b2e426d99e5833ed0437f4fcc3c09000e040b047f5612224'
$item=@($paths|Where-Object path -eq 'Assets/Scripts/Perception/ParkStereoReceiver.cs')
if($item.Count -ne 1){throw 'Missing production source'}
$item[0].sha256='23f0ae75fa6c585d32c5e62b094d683311bdacb12340f1df17e24bb6773799af'

$item=@($paths|Where-Object path -eq 'Assets/Scripts/Perception/DiscoverySelection.cs')
if($item.Count -ne 1){throw 'Missing discovery source'}
$item[0].sha256='b42c7a96ac2514e529eab6ab597ae2cc7318b1f3b42b38460b13c1131c099e15'
$item=@($paths|Where-Object path -eq 'Assets/Scripts/Perception/ParkSharedInterface.cs')
if($item.Count -ne 1){throw 'Missing UI source'}
$item[0].sha256='1954a87404dd08f3a42fe29378cc42e3c5988c0f9a133de7702c6e8783b4d7ff'
$testFiles=foreach($name in 'CalibratedParkReplayChecks','CalibratedRoomMagicChainChecks','CalibratedRoomMagicVariants'){
    foreach($extension in '.cs','.cs.meta'){
        $rel="Assets/Editor/$name$extension"
        $source=if(Test-Path (Join-Path $workspace $rel)){Join-Path $workspace $rel}else{Join-Path $Checkout $rel}
        if($rel -eq 'Assets/Editor/CalibratedRoomMagicChainChecks.cs'){$source=Join-Path $PSScriptRoot 'Shift.cs.txt'}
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
$fallback=@('Assets/Editor/LighterSnapshotChecks.cs','Assets/Editor/RequestedInteractionChecks.cs','Assets/Editor/RequestedInteractionChecks.cs.meta','Assets/Scripts/MagicMR/BimanualScaleGesture.cs','Assets/Scripts/MagicMR/BimanualScaleGesture.cs.meta','Assets/Scripts/MagicMR/LighterModelSettings.cs','Assets/Scripts/MagicMR/LighterModelSettings.cs.meta','Assets/Tests.meta','Assets/Tests/ParkPlayModeChecks.cs','Assets/Tests/ParkPlayModeChecks.cs.meta','Assets/Tests/PlayMode.meta','Assets/Tests/PlayMode/ParkInteractionTests.asmdef','Assets/Tests/PlayMode/ParkInteractionTests.asmdef.meta','Assets/Tests/PlayMode/ParkInteractionTests.cs','Assets/Tests/PlayMode/ParkInteractionTests.cs.meta')
$payloadDelta=@(foreach($f in $frozen){
    $test=@($testFiles|Where-Object path -eq $f.path)
    $source=if($input.overridePaths.PSObject.Properties[$f.path]){Join-Path $workspace $input.overridePaths.($f.path)}elseif($test.Count){$test[0].source}elseif($f.path -notin $fallback){Join-Path $workspace $f.path}else{Join-Path $project $f.path}
    $dest=Join-Path $project $f.path
    $previous=if(Test-Path -LiteralPath $dest -PathType Leaf){(Get-FileHash -LiteralPath $dest).Hash.ToLowerInvariant()}
    if($previous -ne $f.sha256){[ordered]@{path=$f.path;source=$source;oldSha256=$previous;sha256=$f.sha256}}
})
"Production plus tests: $($frozen.Count). Replay fixture: $($fixture.fixtureFiles.Count). Scoped file changes: $($payloadDelta.Count)"
if(!$Run){return}
[System.GC]::Collect()
(Get-Process -Id $PID).MinWorkingSet=1
$free=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB
"After staging checks: $free GiB available"
if((Get-Process Unity -ErrorAction SilentlyContinue) -or (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 6MB){throw 'Wait for native Unity resources'}
$runId="discovery-ui-e7b5a98d-$Tag"
$artifacts=New-Item -ItemType Directory -Path (Join-Path $PSScriptRoot $runId)
$fixtureReceipt=Join-Path $artifacts.FullName 'source-input.json'
@{candidateRoot=$project.Replace('\','/');payloadFiles=$frozen;replayBinding=(Get-FileHash -LiteralPath $prior).Hash}|ConvertTo-Json -Depth 5|Set-Content $fixtureReceipt
$payloadDelta|ConvertTo-Json -Depth 4|Set-Content (Join-Path $artifacts.FullName 'staged-delta.json')
$output="$project/.codex-tmp/park-plant-chain-checks"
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
$pic="$project/.codex-tmp/bridge-plant-live-picf.png"
$photo="$workspace/.codex-tmp/park-plants-calibrated-20261121/Plants/left.png"
$expected='26ab6b03b7035daec6bf238c93e907266d2307049431206a626ebcbaf4a7e172'
if((Test-Path $pic) -or (Get-FileHash $photo).Hash -ne $expected){throw 'Unexpected photo'}
if(Test-Path $output){Move-Item -LiteralPath $output -Destination $previousOutput}
try{
    Copy-Item -LiteralPath $photo -Destination $pic
    foreach($delta in $payloadDelta){
        $dest=Join-Path $project $delta.path
        [void][IO.Directory]::CreateDirectory((Split-Path $dest))
        Copy-Item -LiteralPath $delta.source -Destination $dest
    }
    & (Join-Path $workspace 'Tools/run_room_magic_review_bounded.ps1') -ProjectRoot $project -Check BridgePlantLivePicf -RunId $runId -ProjectInputManifest $fixtureReceipt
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
