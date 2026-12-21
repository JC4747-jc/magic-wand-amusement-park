[CmdletBinding()]
param([Parameter(Mandatory)][string]$Checkout,[switch]$Run,[switch]$Willow,[int]$Trial=2)
$env:MITI_ROOT=(Resolve-Path "$PSScriptRoot/../public-tree-miti360-pilot-20261122").Path
$ErrorActionPreference='Stop'
$workspace=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$project='D:/MagicMRSourceCandidate/20261120'
$prior=Join-Path $workspace 'Reports/public-tree-miti360-hci-20261122/staging-season-willow/fixture.json'
$input=Get-Content (Join-Path $workspace 'Reports/android-tree-jump-20261221/candidate-input.json') -Raw | ConvertFrom-Json
foreach($path in 'Assets/Scripts/Perception/ParkStereoReceiver.cs','Assets/Scripts/Perception/Stereo/StereoPatchMatcher.cs'){
    ($input.payloadFiles|Where-Object path -eq $path).sha256=(Get-FileHash (Join-Path $workspace $path)).Hash.ToLowerInvariant()
    $input.overlayPaths=@($input.overlayPaths)+@($path)
}
$fixture=Get-Content $prior -Raw | ConvertFrom-Json
foreach($file in $fixture.files.psobject.Properties){
    if((Get-FileHash -LiteralPath (Join-Path $fixture.path $file.Name)).Hash -ne $file.Value){throw "Replay fixture drift"}
}
$paths=@($input.payloadFiles|Where-Object path -ne 'Assets/Editor/HciSeasonTreeChecks.cs')
$testFiles=foreach($name in 'HciSeasonTreeChecks.cs','Miti360TreeHciReplay.cs','Miti360TreeHciReplay.cs.meta'){
    $source=if($name -eq 'Miti360TreeHciReplay.cs'){Join-Path $PSScriptRoot 'TreeLive.cs.txt'}elseif($name -eq 'HciSeasonTreeChecks.cs'){Join-Path $PSScriptRoot 'willow.cs.txt'}else{Join-Path $workspace ('Reports/gust-20261218/'+$name)}
    @{path="Assets/Editor/$name";sha256=(Get-FileHash -LiteralPath $source).Hash.ToLowerInvariant();source=$source}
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
    $source=if($test.Count){$test[0].source}elseif($f.path -in $input.overlayPaths){Join-Path $workspace $f.path}else{Join-Path $Checkout $f.path}
    if((Get-FileHash -LiteralPath $source).Hash -ne $f.sha256){throw "Candidate input drift: $($f.path)"}
    $dest=Join-Path $project $f.path
    $previous=if(Test-Path -LiteralPath $dest -PathType Leaf){(Get-FileHash -LiteralPath $dest).Hash.ToLowerInvariant()}
    if($previous -ne $f.sha256){[ordered]@{path=$f.path;source=$source;oldSha256=$previous;sha256=$f.sha256}}
})
"Production plus tests: $($frozen.Count). Replay fixture: 6. Scoped file changes: $($payloadDelta.Count)"
if(!$Run){return}
if((Get-Process Unity -ErrorAction SilentlyContinue) -or (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 6MB){throw 'Wait for native Unity resources'}
$variant=if($Willow){'willow'}else{'season'}
$check=if($Willow){'Miti360WillowTreeHci'}else{'Miti360SeasonTreeHci'}
$runId="tree-stereo-support-20261221-$variant-r$Trial"
$artifacts=New-Item -ItemType Directory -Path (Join-Path $PSScriptRoot $runId)
$fixtureReceipt=Join-Path $artifacts.FullName 'source-input.json'
@{candidateRoot=$project;payloadFiles=$frozen;replayBinding=(Get-FileHash -LiteralPath $prior).Hash}|ConvertTo-Json -Depth 5|Set-Content $fixtureReceipt
$payloadDelta|ConvertTo-Json -Depth 4|Set-Content (Join-Path $artifacts.FullName 'staged-delta.json')
$output="$project/.codex-tmp/miti360-hci-$variant"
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
if(Test-Path $output){Move-Item -LiteralPath $output -Destination $previousOutput}
try{
    foreach($delta in $payloadDelta){
        $dest=Join-Path $project $delta.path
        [void][IO.Directory]::CreateDirectory((Split-Path $dest))
        Copy-Item -LiteralPath $delta.source -Destination $dest
    }
    $tool=Join-Path $workspace 'Tools/run_room_magic_review_bounded.ps1'
    $custom=(Get-Content $tool -Raw).Replace('$PSScriptRoot',"'$workspace/Tools'").Replace("pattern='^PASS: actual ParkTree fantasy variant;';folder='miti360-hci-willow'","pattern='^PASS: Tree PICF scale measurement;';folder='miti360-hci-willow'").Replace('saved ParkTree fantasy willow A/B/C/D on a selected Tree, with synthetic hand trajectories and pose','saved ParkTree fixed-image scale measurement with synthetic pose and pinch')
    $launcher=Join-Path $artifacts.FullName 'bounded.ps1'
    [IO.File]::WriteAllText($launcher,$custom)
    & $launcher -ProjectRoot $project -Check $check -RunId $runId -ProjectInputManifest $fixtureReceipt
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
    if(Test-Path $output){Move-Item -LiteralPath $output -Destination $checkedOutput}
    if(Test-Path $previousOutput){Move-Item -LiteralPath $previousOutput -Destination $output}
    "Fixture restored. Review captures under $checkedOutput"
}

















