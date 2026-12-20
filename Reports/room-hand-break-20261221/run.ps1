[CmdletBinding()]
param([Parameter(Mandatory)][string]$Checkout,[ValidateSet("room","plant")][string]$Mode,[switch]$Run)
$ErrorActionPreference='Stop'
$workspace=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$project='D:/MagicMRSourceCandidate/20261120'
$prior=Join-Path $workspace 'Reports/room-passthrough-20261123-v2/editor-input.json'
if($Mode -eq 'plant'){$prior=Join-Path $workspace 'Reports/bridge-live-plant-20261123-v2/editor-input.json'}
$manifest=Join-Path $workspace 'Reports/android-petal-20261221/candidate-input.json'
if((Get-FileHash $manifest).Hash -ne '4d7afe4f6800ae3d7eb959ed04349f379fe5e68725342c7e8a2433712ca2296f'){throw 'Android manifest drift'}
$input=Get-Content $manifest -Raw|ConvertFrom-Json
$fixture=Get-Content $prior -Raw | ConvertFrom-Json
foreach($file in $fixture.fixtureFiles){
    $path=Join-Path "$project/.codex-tmp/park-$Mode-chain-fixture" $file.path
    if((Get-FileHash -LiteralPath $path).Hash -ne $file.sha256){throw "Replay fixture drift: $($file.path)"}
}
$paths=@($input.payloadFiles)
$edits=@('Assets/Scripts/Perception/ParkSharedInterface.cs')
($paths|Where-Object path -eq $edits[0]).sha256=(Get-FileHash "$workspace/$($edits[0])").Hash.ToLowerInvariant()
$shaderPath=Join-Path $workspace 'Assets/MagicMR/NaturalJellyfish.shader'
if($env:MAGICMR_TAG -ne 'r1'){
    $edits+='Assets/MagicMR/NaturalJellyfish.shader'
    ($paths|Where-Object path -eq $edits[1]).sha256=(Get-FileHash $shaderPath).Hash.ToLowerInvariant()
}
if($env:MAGICMR_TAG -in 'r2','r3','r4','r5'){
    $edits+='Assets/Scripts/MagicMR/ParkActor.cs'
    ($paths|Where-Object path -eq $edits[2]).sha256=(Get-FileHash "$workspace/$($edits[2])").Hash.ToLowerInvariant()
}
$lake='Assets/Scripts/MagicMR/RoomMagicVisual.cs'
$edits+=$lake
($paths|Where-Object path -eq $lake).sha256=(Get-FileHash "$workspace/$lake").Hash.ToLowerInvariant()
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
    $source=if($f.path -eq $edits[1]){$shaderPath}elseif($f.path -in $edits){"$workspace/$($f.path)"}elseif($test.Count){$test[0].source}elseif($f.path -in $input.overlayPaths){Join-Path $workspace $f.path}else{Join-Path $Checkout $f.path}
    if((Get-FileHash -LiteralPath $source).Hash -ne $f.sha256){throw "Candidate input drift: $($f.path)"}
    $dest=Join-Path $project $f.path
    $previous=if(Test-Path -LiteralPath $dest -PathType Leaf){(Get-FileHash -LiteralPath $dest).Hash.ToLowerInvariant()}
    if($previous -ne $f.sha256){[ordered]@{path=$f.path;source=$source;oldSha256=$previous;sha256=$f.sha256}}
})
"Production plus tests: $($frozen.Count). Replay fixture: $($fixture.fixtureFiles.Count). Scoped file changes: $($payloadDelta.Count)"
if(!$Run){return}
if((Get-Process Unity -ErrorAction SilentlyContinue) -or (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 6MB){throw 'Wait for native Unity resources'}
$runId=if($Mode -eq 'plant'){"room-hand-break-20261221-plant-$env:MAGICMR_TAG"}else{"room-hand-break-20261221-room-$env:MAGICMR_TAG"}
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
