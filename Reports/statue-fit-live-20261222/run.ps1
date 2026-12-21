[CmdletBinding()]
param([Parameter(Mandatory)][string]$Checkout,[switch]$Run,[ValidatePattern("^[a-z0-9]+$")][string]$Tag)
$ErrorActionPreference='Stop'
$workspace=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$project='D:/MagicMRSourceCandidate/20261120'
$manifest=Join-Path $workspace 'Reports/android-pet-menu-20261222/candidate-input.json'
if((Get-FileHash $manifest).Hash -ne '02077c16d8520a42c535fdaf4c5191f5a34569f5133f4f413859c0b0b6fbc17b'){throw 'Android manifest drift'}
$input=Get-Content $manifest -Raw|ConvertFrom-Json
$paths=@($input.payloadFiles)
$edits=@()
$actor='Assets/Scripts/MagicMR/ParkActor.cs'
$candidate=Join-Path $workspace 'Reports/statue-fit-20261222/Actor.cs.txt'
($paths|Where-Object path -eq $actor).sha256='4a152ad042a291159d029bdd4b21c59fe94728193b949e5cdfb0d402ffd8bf1a'
$binding=Join-Path $workspace 'Reports/statue-calibrated-hci-20261123/input-v6.json'
if((Get-FileHash $binding).Hash -ne 'D992262A8DD374F429AEA53DD15134CD4BB957A93D8CEA7537EDC5C46401A4E5'){throw 'fixture manifest'}
$fixtures=(Get-Content $binding -Raw|ConvertFrom-Json -AsHashtable).fixtures
foreach($k in $fixtures.Keys){
 if((Get-FileHash "$project/.codex-tmp/statue-calibrated-hci-fixture/$k").Hash -ne $fixtures[$k]){throw $k}
}
$runner=Join-Path $workspace 'Tools/run_room_magic_review_bounded.ps1'
if((Get-FileHash $runner).Hash -ne 'D9FDED80531ACFFB2193C3245B0DE4774B66B6F134B74AE21B673D3DA6C135FB'){throw 'runner'}
$harness='Assets/Editor/StatueCalibratedHciChecks.cs'
$check=Join-Path $PSScriptRoot 'Chain.cs.txt'
$meta=Join-Path $PSScriptRoot 'test-meta.txt'
$frozen=$paths+@(@{path=$harness;sha256=(Get-FileHash $check).Hash.ToLowerInvariant()},@{path=($harness+'.meta');sha256=(Get-FileHash $meta).Hash.ToLowerInvariant()})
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
    $source=if($f.path -eq $actor){$candidate}elseif($f.path -eq $harness){$check}elseif($f.path -eq "$harness.meta"){$meta}elseif($f.path -in $edits -or $f.path -in $input.overlayPaths){Join-Path $workspace $f.path}else{Join-Path $Checkout $f.path}
    if((Get-FileHash -LiteralPath $source).Hash -ne $f.sha256){throw "Candidate input drift: $($f.path)"}
    $dest=Join-Path $project $f.path
    $previous=if(Test-Path -LiteralPath $dest -PathType Leaf){(Get-FileHash -LiteralPath $dest).Hash.ToLowerInvariant()}
    if($previous -ne $f.sha256){[ordered]@{path=$f.path;source=$source;oldSha256=$previous;sha256=$f.sha256}}
})
"Production plus tests: $($frozen.Count). Scoped file changes: $($payloadDelta.Count)"
if(!$Run){return}
[GC]::Collect()
for($attempt=0; $attempt -lt 20; $attempt++){
 if((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -ge 6MB){break}
 Start-Sleep -Seconds 2
}
if((Get-Process Unity -ErrorAction SilentlyContinue) -or (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 6MB){throw 'Wait for native Unity resources'}
$runId="statue-fit-live-20261222-$Tag"
$artifacts=New-Item -ItemType Directory -Path (Join-Path $PSScriptRoot $runId)
$fixtureReceipt=Join-Path $artifacts.FullName 'source-input.json'
@{candidateRoot=$project;payloadFiles=$frozen}|ConvertTo-Json -Depth 5|Set-Content $fixtureReceipt
$payloadDelta|ConvertTo-Json -Depth 4|Set-Content (Join-Path $artifacts.FullName 'staged-delta.json')
$output="$project/.codex-tmp/statue-calibrated-hci-checks"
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
    [GC]::Collect()
    & $runner -ProjectRoot $project -Check StatueCalibratedHci -RunId $runId -ProjectInputManifest $fixtureReceipt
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
