[CmdletBinding()]
param([Parameter(Mandatory)][string]$Checkout,[switch]$Run,[ValidatePattern("^[a-z0-9]+$")][string]$Tag)
$ErrorActionPreference='Stop'
$workspace=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$project='D:/MagicMRSourceCandidate/20261120'

if($Run -and $env:MAGIC_INTEGRATED_MODE -ne 'live'){throw 'Use prepare.py to run with resource and project guards'}
$manifest=Join-Path $PSScriptRoot 'live-input.json'
if((Get-FileHash $manifest).Hash -ne '6d14d5848d0a5cb96454055afa6f6057318b8d33e0102bf733b56598b8fde665'){throw 'Input manifest drift'}
$plan=Get-Content $manifest -Raw|ConvertFrom-Json
if((Resolve-Path $Checkout).Path -ne (Resolve-Path $plan.checkout).Path){throw 'Wrong candidate checkout'}
$frozen=@($plan.payloadFiles)
$prior=Join-Path $workspace 'Reports/bridge-live-plant-20261123-v2/editor-input.json'
$fixture=Get-Content $prior -Raw | ConvertFrom-Json
foreach($file in $fixture.fixtureFiles){
    $path=Join-Path "$project/.codex-tmp/park-plant-chain-fixture" $file.path
    if((Get-FileHash -LiteralPath $path).Hash -ne $file.sha256){throw "Replay fixture drift: $($file.path)"}
}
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
    $source=Join-Path $Checkout $f.path
    if($f.path -eq 'Assets/Editor/CalibratedRoomMagicChainChecks.cs'){
        $source=Join-Path $PSScriptRoot '../plant-live-2b17e56a/Shift.cs.txt'
    }
    if((Get-FileHash $source).Hash -ne $f.sha256){throw "Candidate input drift: $($f.path)"}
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
$runId="integrated-fef665da-$Tag"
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
    foreach($f in $frozen){
        if((Get-FileHash (Join-Path $project $f.path)).Hash -ne $f.sha256){throw "Staged input drift: $($f.path)"}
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
