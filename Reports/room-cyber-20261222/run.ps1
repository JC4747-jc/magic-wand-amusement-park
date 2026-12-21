[CmdletBinding()]
param([Parameter(Mandatory)][string]$Checkout,[switch]$Run,[ValidateSet('BridgeRoutes')][string]$Check='BridgeRoutes')
$folder=@{RoomMagic='hci-room-magic';LegacyStartup='legacy-startup';BridgeRoutes='park-bridge-route-checks';CaptureTimeline='capture-animation-timeline';SampleCaptureTimeline='sample-capture-animation-timeline'}[$Check]
$ErrorActionPreference='Stop'
$workspace=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$project='D:/MagicMRSourceCandidate/20261120'
$manifest=Join-Path $workspace 'Reports/android-gap-20261222/candidate-input.json'
if((Get-FileHash $manifest).Hash -ne '164f6aec359ecb659d29ee0c2ce62124a93ec9c2a13065cc0f95efb189b69203'){throw 'Manifest drift'}
$input=Get-Content $manifest -Raw|ConvertFrom-Json
$paths=@($input.payloadFiles)
$statue='Assets/MagicMR/Park/ParkStatue.prefab'
$input.overridePaths | Add-Member -Force -MemberType NoteProperty -Name $statue -Value 'Reports/room-cyber-20261222/statue.prefab.txt'
($paths | Where-Object path -eq $statue).sha256='5b915ff4a6601f6be0542b6cb346397ed3fc125523ab84653b42d3b574b52116'
$controller='Assets/Scripts/MagicMR/ParkController.cs'
$input.overridePaths | Add-Member -Force -MemberType NoteProperty -Name $controller -Value 'Reports/room-cyber-20261222/controller.cs.txt'
($paths | Where-Object path -eq $controller).sha256='b39db550bdb6832d66cfea051e993afde65930c1131cd2b795a12b324b243dfa'
$frozen=$paths
$extras=@{}
if($Check -eq 'BridgeRoutes'){
    foreach($e in 'cs','meta'){
        $k='Assets/Editor/ParkBridgeRouteChecks.cs'
        if($e -eq 'meta'){$k+='.meta'}
        $extras[$k]=Join-Path $PSScriptRoot "routes.$e.txt"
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
$fallback=@('Assets/Editor/LighterSnapshotChecks.cs','Assets/Editor/RequestedInteractionChecks.cs','Assets/Editor/RequestedInteractionChecks.cs.meta','Assets/Scripts/MagicMR/BimanualScaleGesture.cs','Assets/Scripts/MagicMR/BimanualScaleGesture.cs.meta','Assets/Scripts/MagicMR/LighterModelSettings.cs','Assets/Scripts/MagicMR/LighterModelSettings.cs.meta','Assets/Tests.meta','Assets/Tests/ParkPlayModeChecks.cs','Assets/Tests/ParkPlayModeChecks.cs.meta','Assets/Tests/PlayMode.meta','Assets/Tests/PlayMode/ParkInteractionTests.asmdef','Assets/Tests/PlayMode/ParkInteractionTests.asmdef.meta','Assets/Tests/PlayMode/ParkInteractionTests.cs','Assets/Tests/PlayMode/ParkInteractionTests.cs.meta')
$payloadDelta=@(foreach($f in $frozen){
    $source=if($input.overridePaths.PSObject.Properties[$f.path]){Join-Path $workspace $input.overridePaths.($f.path)}elseif($extras.ContainsKey($f.path)){$extras[$f.path]}elseif($f.path -notin $fallback){Join-Path $workspace $f.path}else{Join-Path $project $f.path}
    if((Get-FileHash -LiteralPath $source).Hash -ne $f.sha256){throw "Candidate input drift: $($f.path)"}
    $dest=Join-Path $project $f.path
    $previous=if(Test-Path -LiteralPath $dest -PathType Leaf){(Get-FileHash -LiteralPath $dest).Hash.ToLowerInvariant()}
    if($previous -ne $f.sha256){[ordered]@{path=$f.path;source=$source;oldSha256=$previous;sha256=$f.sha256}}
})
"Production plus tests: $($frozen.Count). Scoped file changes: $($payloadDelta.Count)"
if(!$Run){return}
[GC]::Collect()
for($w=0;$w -lt 55 -and (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 6.06MB;$w++){Start-Sleep -Seconds 1}
if((Get-Process Unity -ErrorAction SilentlyContinue) -or (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 6MB){throw 'Wait for native Unity resources'}
$runId="room-cyber-20261222-$Check-v$env:MAGICMR_TAG"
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
