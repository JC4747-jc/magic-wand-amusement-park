[CmdletBinding()]
param([Parameter(Mandatory)][string]$Checkout,[switch]$Run,[string]$Tag="a")
$Check="BugReward"
$folder="hci-bug-outcome"
$ErrorActionPreference='Stop'
$workspace=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$project='D:/MagicMRSourceCandidate/20261120'
$manifest=Join-Path $workspace 'Reports/android-barkview-20261221/candidate-input.json'
if((Get-FileHash $manifest).Hash -ne '25b424d9e6b7bf02a1490990fa667302e2b12a134bfe10adb1a16d3aabb09041'){throw 'Android manifest drift'}
$input=Get-Content $manifest -Raw|ConvertFrom-Json
$paths=@($input.payloadFiles)
$frozen=$paths
$extras=@{}
$controller='Assets/Scripts/MagicMR/ParkController.cs'
$extras[$controller]=Join-Path $workspace $controller
if($Tag -eq 'control'){
    $extras[$controller]=Join-Path $PSScriptRoot 'control.cs.txt'
    if((Get-FileHash $extras[$controller]).Hash -ne ($frozen|Where-Object path -eq $controller).sha256){throw 'Control drift'}
}
($frozen|Where-Object path -eq $controller).sha256=(Get-FileHash $extras[$controller]).Hash.ToLowerInvariant()
$test='Assets/Editor/HciBugOutcomeChecks.cs'
$extras[$test]=Join-Path $PSScriptRoot 'Replay.cs.txt'
($frozen|Where-Object path -eq $test).sha256=(Get-FileHash $extras[$test]).Hash.ToLowerInvariant()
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
$until=(Get-Date).AddSeconds(20)
while((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 6MB -and (Get-Date) -lt $until){Start-Sleep -Seconds 2}
if((Get-Process Unity -ErrorAction SilentlyContinue) -or (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 6MB){throw 'Wait for native Unity resources'}
$runId="bugs-switch-20261221-$Tag"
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
    & (Join-Path $workspace 'Reports/bugs-current-20261220/bounded.ps1') -ProjectRoot $project -Check $Check -RunId $runId -ProjectInputManifest $fixtureReceipt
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
