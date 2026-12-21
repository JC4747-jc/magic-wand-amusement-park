[CmdletBinding()]
param([Parameter(Mandatory)][string]$Checkout,[switch]$Run,[ValidateSet('BridgeRoutes','StatuePlayback')][string]$Check='BridgeRoutes')
$folder=@{StatuePlayback='hci-statue-playback';RoomMagic='hci-room-magic';LegacyStartup='legacy-startup';BridgeRoutes='park-bridge-route-checks';CaptureTimeline='capture-animation-timeline';SampleCaptureTimeline='sample-capture-animation-timeline'}[$Check]
$ErrorActionPreference='Stop'
$workspace=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$project='D:/MagicMRSourceCandidate/20261120'
$manifest=Join-Path $workspace 'Reports/android-stereo-light-20261221/candidate-input.json'
if((Get-FileHash $manifest).Hash -ne 'cab39f46aedf8b9336601f1eb06e216ee7a11cf0eba23dc90a10beeabe398bd9'){throw 'Manifest drift'}
$input=Get-Content $manifest -Raw|ConvertFrom-Json
$paths=@($input.payloadFiles)
$frozen=$paths
$tree='Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs'
$extras=@{$tree=(Join-Path $workspace $tree)}
($paths|Where-Object path -eq $tree).sha256=(Get-FileHash $extras[$tree]).Hash.ToLowerInvariant()
$actor='Assets/Scripts/MagicMR/ParkActor.cs'
$extras[$actor]=Join-Path $workspace $actor
($paths|Where-Object path -eq $actor).sha256=(Get-FileHash $extras[$actor]).Hash.ToLowerInvariant()
$editor='Assets/Editor/HciSeasonTreeChecks.cs'
$extras[$editor]=Join-Path $workspace $editor
($paths|Where-Object path -eq $editor).sha256=(Get-FileHash $extras[$editor]).Hash.ToLowerInvariant()
$rig='Assets/Scripts/MagicMR/NaturalStatueStretch.cs'
$extras[$rig]=Join-Path $workspace $rig
($paths|Where-Object path -eq $rig).sha256=(Get-FileHash $extras[$rig]).Hash.ToLowerInvariant()
if($Check -eq 'BridgeRoutes'){
    foreach($e in 'cs','meta'){
        $k='Assets/Editor/ParkBridgeRouteChecks.cs'
        if($e -eq 'meta'){$k+='.meta'}
        $extras[$k]=Join-Path $PSScriptRoot "routes.$e.txt"
        if($e -eq "cs" -and $env:MAGICMR_TAG -eq "4"){$extras[$k]=Join-Path $PSScriptRoot "dog.cs.txt"}
        $frozen+=@{path=$k;sha256=(Get-FileHash $extras[$k]).Hash.ToLowerInvariant()}
    }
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
    $source=if($extras.ContainsKey($f.path)){$extras[$f.path]}elseif($f.path -in $input.overlayPaths){Join-Path $workspace $f.path}else{Join-Path $Checkout $f.path}
    if((Get-FileHash -LiteralPath $source).Hash -ne $f.sha256){throw "Candidate input drift: $($f.path)"}
    $dest=Join-Path $project $f.path
    $previous=if(Test-Path -LiteralPath $dest -PathType Leaf){(Get-FileHash -LiteralPath $dest).Hash.ToLowerInvariant()}
    if($previous -ne $f.sha256){[ordered]@{path=$f.path;source=$source;oldSha256=$previous;sha256=$f.sha256}}
})
"Production plus tests: $($frozen.Count). Scoped file changes: $($payloadDelta.Count)"
if(!$Run){return}
if((Get-Process Unity -ErrorAction SilentlyContinue) -or (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 6MB){throw 'Wait for native Unity resources'}
$runId="pet-distance-20261221-$Check-v$env:MAGICMR_TAG"
$artifacts=New-Item -ItemType Directory -Path (Join-Path $PSScriptRoot $runId)
$fixtureReceipt=Join-Path $artifacts.FullName 'source-input.json'
@{candidateRoot=$project;payloadFiles=$frozen}|ConvertTo-Json -Depth 5|Set-Content $fixtureReceipt
$payloadDelta|ConvertTo-Json -Depth 4|Set-Content (Join-Path $artifacts.FullName 'staged-delta.json')
$output="$project/.codex-tmp/$folder"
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
    & (Join-Path $workspace 'Tools/run_room_magic_review_bounded.ps1') -ProjectRoot $project -Check $Check -RunId $runId -ProjectInputManifest $fixtureReceipt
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
