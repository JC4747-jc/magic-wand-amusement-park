[CmdletBinding()]
param([Parameter(Mandatory)][string]$Checkout,[switch]$Run,[ValidateSet('SeasonTree')][string]$Check='SeasonTree')
$folder=@{RoomMagic='hci-room-magic';LegacyStartup='legacy-startup';SeasonTree='hci-season-tree';CaptureTimeline='capture-animation-timeline';SampleCaptureTimeline='sample-capture-animation-timeline'}[$Check]
$ErrorActionPreference='Stop'
$workspace=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$project='D:/MagicMRSourceCandidate/20261120'
$manifest=Join-Path $workspace 'Reports/android-aurora-20261221/candidate-input.json'
if((Get-FileHash $manifest).Hash -ne '3d439930d50f5c860ab6540e797ce2c8e5fa7449d7e5ace0e3cc7f471c6dc0e4'){throw 'Manifest drift'}
$input=Get-Content $manifest -Raw|ConvertFrom-Json
$paths=@($input.payloadFiles)
$extras=@{}
$frozen=$paths
switch($env:MAGICMR_TAG){
    '1' {
        $extras['Assets/MagicMR/NaturalTreeLeaves.shader']=Join-Path $PSScriptRoot '1NaturalTreeLeaves.shader.txt'
        ($paths|Where-Object path -eq 'Assets/MagicMR/NaturalTreeLeaves.shader').sha256='b4329e327fc1a1fca099b22c324e7f340323477fc1f5148f44f2dfd384235cee'
        $extras['Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs']=Join-Path $PSScriptRoot '1ParkActor.NaturalTrees.cs.txt'
        ($paths|Where-Object path -eq 'Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs').sha256='3ab05b406e48e9f8b2cb6450432557d45586fe5aa37c6473cab9d5a88c48ac6e'
    }
    '2' {
        $extras['Assets/MagicMR/NaturalTreeLeaves.shader']=Join-Path $PSScriptRoot '2NaturalTreeLeaves.shader.txt'
        ($paths|Where-Object path -eq 'Assets/MagicMR/NaturalTreeLeaves.shader').sha256='d4f5c349c23237d2f6608c5a3d1ead1e12bdcca7ed46f6f0241ab846034a5c9c'
        $extras['Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs']=Join-Path $PSScriptRoot '2ParkActor.NaturalTrees.cs.txt'
        ($paths|Where-Object path -eq 'Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs').sha256='d60fe9695e3376a9f0f52a7758bb1ecd679afcd9e54c72e4110e71ba1b842b72'
    }
    default {throw 'Unknown revision'}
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
    $source=if($extras.ContainsKey($f.path)){$extras[$f.path]}elseif($f.path -like 'Assets/Editor/RoomSpellPreview.cs*' -or $f.path -in $input.overlayPaths){Join-Path $workspace $f.path}else{Join-Path $Checkout $f.path}
    if((Get-FileHash -LiteralPath $source).Hash -ne $f.sha256){throw "Candidate input drift: $($f.path)"}
    $dest=Join-Path $project $f.path
    $previous=if(Test-Path -LiteralPath $dest -PathType Leaf){(Get-FileHash -LiteralPath $dest).Hash.ToLowerInvariant()}
    if($previous -ne $f.sha256){[ordered]@{path=$f.path;source=$source;oldSha256=$previous;sha256=$f.sha256}}
})
"Production plus tests: $($frozen.Count). Scoped file changes: $($payloadDelta.Count)"
if(!$Run){return}
if((Get-Process Unity -ErrorAction SilentlyContinue) -or (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 6MB){throw 'Wait for native Unity resources'}
$runId="season-fronds-20261221-$Check-v$env:MAGICMR_TAG"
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
