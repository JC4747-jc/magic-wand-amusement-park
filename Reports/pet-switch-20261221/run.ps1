[CmdletBinding()]
param([Parameter(Mandatory)][string]$Checkout,[switch]$Run,[ValidateSet("cat","dog")][string]$Mode,[string]$RunId)
$ErrorActionPreference='Stop'
$workspace=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$project=(Resolve-Path 'D:/MagicMRSourceCandidate/20261120').Path
$Build=$false
$prior=Join-Path $workspace 'Reports/bridge-live-pet-dog-metric-20261123-v1/editor-input.json'
if($Mode -eq 'cat'){$prior=Join-Path $workspace 'Reports/bridge-live-pet-metric-20261123-v6/editor-input.json'}
$input=Get-Content (Join-Path $workspace 'Reports/android-tips-20261221/candidate-input.json') -Raw | ConvertFrom-Json
$fixture=Get-Content $prior -Raw | ConvertFrom-Json
$stage="$workspace/.codex-tmp/$Mode-view-20261218"
foreach($frame in $fixture.frames){
 foreach($item in $frame.files.psobject.Properties){
    $path="$stage/fixture/"+([int]$frame.source).ToString("D5")+"/"+$item.Name
    if((Get-FileHash $path).Hash -ne $item.Value){throw "Fixture drift"}
 }
}
$paths=@($input.payloadFiles)
$actor='Assets/Scripts/MagicMR/ParkActor.cs'
($paths|Where-Object path -eq $actor).sha256=(Get-FileHash "$workspace/$actor").Hash.ToLowerInvariant()
$testFiles=if(!$Build){foreach($name in 'CalibratedParkReplayChecks','PetLiveRecognitionMetric','PetLiveRecognitionChecks','PetLiveRecognitionHead'){
    foreach($extension in '.cs','.cs.meta'){
        $rel="Assets/Editor/$name$extension"
        $source=Join-Path "$workspace/.codex-tmp/$RunId" $rel
        @{path=$rel;sha256=(Get-FileHash -LiteralPath $source).Hash.ToLowerInvariant();source=$source}
    }
}
}
$frozen=@($paths)+@($testFiles | Where-Object {$_} | ForEach-Object {[pscustomobject]@{path=$_.path;sha256=$_.sha256}})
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
    $source=if($test.Count){$test[0].source}elseif($f.path -in $input.overlayPaths){Join-Path $workspace $f.path}else{Join-Path $Checkout $f.path}
    if((Get-FileHash -LiteralPath $source).Hash -ne $f.sha256){throw "Candidate input drift: $($f.path)"}
    $dest=Join-Path $project $f.path
    $previous=if(Test-Path -LiteralPath $dest -PathType Leaf){(Get-FileHash -LiteralPath $dest).Hash.ToLowerInvariant()}
    if($previous -ne $f.sha256){[ordered]@{path=$f.path;source=$source;oldSha256=$previous;sha256=$f.sha256}}
})
"Production plus tests: $($frozen.Count). Replay fixture: $($fixture.frames.Count). Scoped file changes: $($payloadDelta.Count)"
if(!$Run){return}
if($Build){
    $tools=@(
        'D:/MagicMRTraining/yolo-cuda-20261118/venv/Scripts/python.exe',
        'D:/Unity/Hub/Editor/6000.0.26f1/Editor/Data/PlaybackEngines/AndroidPlayer/SDK/build-tools/34.0.0/zipalign.exe',
        'D:/Unity/Hub/Editor/6000.0.26f1/Editor/Data/PlaybackEngines/AndroidPlayer/SDK/build-tools/34.0.0/lib/apksigner.jar'
    )
    foreach($toolPath in $tools){if(!(Test-Path -LiteralPath $toolPath -PathType Leaf)){throw "Missing verification executable: $toolPath"}}
}
if((Get-Process Unity -ErrorAction SilentlyContinue) -or (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 6MB){throw 'Wait for native Unity resources'}
$artifacts=New-Item -ItemType Directory -Path (Join-Path $PSScriptRoot $runId)
$fixtureReceipt=Join-Path $artifacts.FullName 'source-input.json'
@{candidateRoot=$project.Replace('\','/');payloadFiles=$frozen;replayBinding=(Get-FileHash -LiteralPath $prior).Hash}|ConvertTo-Json -Depth 5|Set-Content $fixtureReceipt
$payloadDelta|ConvertTo-Json -Depth 4|Set-Content (Join-Path $artifacts.FullName 'staged-delta.json')
$output="$project/.codex-tmp/pet-live-dog-metric-checks"
if($Mode -eq 'cat'){$output="$project/.codex-tmp/pet-live-metric-checks"}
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
if(!$Build -and (Test-Path $output)){Move-Item -LiteralPath $output -Destination $previousOutput}
$pic="$project/.codex-tmp/pet-live-dog-metric-fixture"
$check='BridgePetDogMetric'
if($Mode -eq 'cat'){$check='BridgePetMetricPicf';$pic="$project/.codex-tmp/pet-live-metric-fixture"}
if(Test-Path $pic){throw 'Existing dog fixture'}
try{
    Copy-Item -LiteralPath "$stage/fixture" -Destination $pic -Recurse
    $other=if($Mode -eq 'cat'){'dog'}else{'cat'}
    $alt=if($Mode -eq 'cat'){'bridge-live-pet-dog-metric-20261123-v1'}else{'bridge-live-pet-metric-20261123-v6'}
    $manifest=Get-Content "$workspace/Reports/$alt/editor-input.json" -Raw | ConvertFrom-Json
    Copy-Item -LiteralPath "$workspace/.codex-tmp/$other-view-20261218/fixture" -Destination "$pic/other" -Recurse
    foreach($frame in $manifest.frames){
        foreach($item in $frame.files.psobject.Properties){
            $path="$pic/other/"+([int]$frame.source).ToString("D5")+"/"+$item.Name
            if((Get-FileHash $path).Hash -ne $item.Value){throw "Other fixture drift"}
        }
    }
    Copy-Item -LiteralPath "$workspace/.codex-tmp/$RunId/empty.jpg" -Destination "$pic/empty.jpg"
    foreach($delta in $payloadDelta){
        $dest=Join-Path $project $delta.path
        [void][IO.Directory]::CreateDirectory((Split-Path $dest))
        Copy-Item -LiteralPath $delta.source -Destination $dest
    }
    & (Join-Path $workspace 'Tools/run_room_magic_review_bounded.ps1') -ProjectRoot $project -Check $check -RunId $runId -ProjectInputManifest $fixtureReceipt
}finally{
    $editing=@(Get-CimInstance Win32_Process -Filter "Name='Unity.exe'" | Where-Object {$_.CommandLine -and $_.CommandLine.Replace('\','/').Contains($project)})
    if($editing.Count){throw 'Fixture Unity still running. Restore only after it exits.'}
    if(Test-Path $pic){Move-Item -LiteralPath $pic -Destination (Join-Path $artifacts.FullName 'fixture')}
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
    if(!$Build -and (Test-Path $output)){Move-Item -LiteralPath $output -Destination $checkedOutput}
    if(!$Build -and (Test-Path $previousOutput)){Move-Item -LiteralPath $previousOutput -Destination $output}
    if($Build){"Fixture restored. Build evidence: $($artifacts.FullName)"}else{"Fixture restored. Review captures under $checkedOutput"}
}





















