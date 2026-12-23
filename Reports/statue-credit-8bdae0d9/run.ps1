[CmdletBinding()]
param([switch]$Run,[Parameter(Mandatory)][string]$Tag)
$ErrorActionPreference='Stop'
$Check='BridgeRoutes'
$folder='park-bridge-route-checks'
$workspace=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$project='D:/MagicMRSourceCandidate/20261120'
$manifest=Join-Path $workspace 'Reports/integrated-fef665da/android-input.json'
if((Get-FileHash $manifest).Hash -ne 'df5b6bdddd978ac23ba1dd60a6b8ae23db5c1acd88b27f8a4162b83f91f93a79'){throw 'Manifest drift'}
$plan=Get-Content $manifest -Raw|ConvertFrom-Json
$checkout=$plan.checkout
$narrative='Assets/Scripts/MagicMR/ParkActor.StatueNarrative.cs'
$override=@{$narrative=Join-Path $PSScriptRoot 'ParkActor.StatueNarrative.cs.txt'}
$pins=@{$narrative='91d1228582e90cfa68c15cec467bbf9755558904b99859da86a8db9de3495269'}
$frozen=@(foreach($f in $plan.payloadFiles){
    if($pins.ContainsKey($f.path)){
        if($f.sha256 -ne '0efe46d8fcab678e4742c5dfb69be260b496ac57227ad05ae2d04a3b7b1d6360'){throw 'Unexpected narrative base'}
        [pscustomobject]@{path=$f.path;sha256=$pins[$f.path]}
    }else{[pscustomobject]@{path=$f.path;sha256=$f.sha256}}
})
$routes=Join-Path $workspace 'Reports/statue-context-20261222'
foreach($e in @(@('cs','ec07594ebf38056008cbcb0dca76186e9d12a19bda0b3d56291ec1f205c5a293'),@('meta','69f19dba1ce1791bcc971b1fbc24bd7be9473854d7d306ffa8fd13a6c073693a'))){
    $k='Assets/Editor/ParkBridgeRouteChecks.cs'+$(if($e[0] -eq 'meta'){'.meta'}else{''})
    $override[$k]=Join-Path $routes "routes.$($e[0]).txt"
    $frozen+=[pscustomobject]@{path=$k;sha256=$e[1]}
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
    $source=if($override.ContainsKey($f.path)){$override[$f.path]}else{Join-Path $checkout $f.path}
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
$runId="statue-credit-8bdae0d9-$Check-$Tag"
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
