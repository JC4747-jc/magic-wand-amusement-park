[CmdletBinding()]
param([Parameter(Mandatory)][string]$Checkout,[switch]$Run,[switch]$Build)
$ErrorActionPreference='Stop'
$workspace=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$project=(Resolve-Path 'D:/MagicMRSourceCandidate/20261120').Path
$prior=Join-Path $workspace 'Reports/room-passthrough-20261123-v2/editor-input.json'
$input=Get-Content (Join-Path $PSScriptRoot 'candidate-input.json') -Raw | ConvertFrom-Json
$fixture=Get-Content $prior -Raw | ConvertFrom-Json
foreach($file in $fixture.fixtureFiles){
    $path=Join-Path "$project/.codex-tmp/park-room-chain-fixture" $file.path
    if((Get-FileHash -LiteralPath $path).Hash -ne $file.sha256){throw "Replay fixture drift: $($file.path)"}
}
$paths=@($input.payloadFiles)
if(!$Build){throw 'Android only'}
$proof=Join-Path $PSScriptRoot 'android-filament-20261221-r1'
if((Get-FileHash "$proof/build.log").Hash -ne '2E47CAD41A2F5DC0F123DD47DACD2548A16F7C5F1564C3F6F81D7362D38498A2' -or
   (Get-FileHash "$proof/source-input.json").Hash -ne '03D1E027EE7EF028934B88BE8C232D975123EDF7BCABE0D698FBBFFF3CA78F54'){throw 'Preflight evidence changed'}
foreach($mark in 'PARK_NATURAL_MODEL_CHECKS_PASS','PARK_SHARED_INTERACTION_REGRESSION_PASS','PROJECT_SCENE_AUDIT_PASS','STEREO_INTEGRATION_CHECKS_PASS','F2G_POSE_CHECKS_PASS'){
 if(!(Select-String -LiteralPath "$proof/build.log" -Pattern "^$mark" -Quiet)){throw "Missing $mark"}
}
$checked=@((Get-Content "$proof/source-input.json" -Raw|ConvertFrom-Json).payloadFiles)
if($checked.Count -ne 1858 -or $paths.Count -ne 1858){throw 'Count drift'}
for($k=0;$k -lt $paths.Count;$k++){
 if($checked[$k].path -cne $paths[$k].path -or $checked[$k].sha256 -ne $paths[$k].sha256){throw 'Inputs changed after preflight'}
}
$checks=@{
 'Assets/Editor/ResourceBoundedAndroidBuild.cs'='ParkNaturalModelChecks.Run();ParkSharedInteractionChecks.Run();'
 'Assets/Editor/AllScenesValidationBuild.cs'='ProjectSceneAudit.Run();StereoIntegrationChecks.Run();F2GPoseChecks.Run();'
}
$staged=@{}
foreach($f in $paths){
 if(!$checks.ContainsKey($f.path)){continue}
 $src=if($f.path -in $input.overlayPaths){Join-Path $workspace $f.path}else{Join-Path $Checkout $f.path}
 if((Get-FileHash $src).Hash -ne $f.sha256){throw 'Editor input drift'}
 $raw=[IO.File]::ReadAllText($src)
 $marker=$checks[$f.path]
 if($raw.IndexOf($marker) -lt 0 -or $raw.IndexOf($marker) -ne $raw.LastIndexOf($marker)){throw 'Unknown build entry'}
 $dest=Join-Path $PSScriptRoot ((Split-Path $src -Leaf)+'.stage')
 $text=$raw.Replace($marker,'Debug.Log("ANDROID_PREFLIGHT_REUSED: 2E47CAD41A2F");')
 if(!(Test-Path $dest)){[IO.File]::WriteAllText($dest,$text,[Text.UTF8Encoding]::new($false))}
 if([IO.File]::ReadAllText($dest) -cne $text){throw 'Unexpected stage'}
 $staged[$f.path]=$dest
 $f.sha256=(Get-FileHash $dest).Hash.ToLowerInvariant()
}
if($staged.Count -ne 2){throw 'Missing editor entry points'}
$testFiles=if(!$Build){foreach($name in 'CalibratedParkReplayChecks','CalibratedRoomMagicChainChecks','CalibratedRoomMagicVariants'){
    foreach($extension in '.cs','.cs.meta'){
        $rel="Assets/Editor/$name$extension"
        $source=if($extension -eq '.cs'){Join-Path $workspace $rel}else{Join-Path $Checkout $rel}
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
    $source=if($staged.ContainsKey($f.path)){$staged[$f.path]}elseif($test.Count){$test[0].source}elseif($f.path -in $input.overlayPaths){Join-Path $workspace $f.path}else{Join-Path $Checkout $f.path}
    if((Get-FileHash -LiteralPath $source).Hash -ne $f.sha256){throw "Candidate input drift: $($f.path)"}
    $dest=Join-Path $project $f.path
    $previous=if(Test-Path -LiteralPath $dest -PathType Leaf){(Get-FileHash -LiteralPath $dest).Hash.ToLowerInvariant()}
    if($previous -ne $f.sha256){[ordered]@{path=$f.path;source=$source;oldSha256=$previous;sha256=$f.sha256}}
})
"Production plus tests: $($frozen.Count). Replay fixture: $($fixture.fixtureFiles.Count). Scoped file changes: $($payloadDelta.Count)"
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
$runId=if($Build){'android-filament-20261221-r8'}else{'bridge-filament-20261221-r8'}
$artifacts=New-Item -ItemType Directory -Path (Join-Path $PSScriptRoot $runId)
$fixtureReceipt=Join-Path $artifacts.FullName 'source-input.json'
@{candidateRoot=$project;payloadFiles=$frozen;replayBinding=(Get-FileHash -LiteralPath $prior).Hash}|ConvertTo-Json -Depth 5|Set-Content $fixtureReceipt
$payloadDelta|ConvertTo-Json -Depth 4|Set-Content (Join-Path $artifacts.FullName 'staged-delta.json')
$output="$project/.codex-tmp/bridge-room-chain-checks"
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
try{
    foreach($delta in $payloadDelta){
        $dest=Join-Path $project $delta.path
        [void][IO.Directory]::CreateDirectory((Split-Path $dest))
        Copy-Item -LiteralPath $delta.source -Destination $dest
    }
    if($Build){
        $apk=Join-Path $project 'Builds/Android/AllScenesValidation.apk'
        if(Test-Path -LiteralPath $apk){
            $priorApk=Join-Path (Split-Path $apk) 'AllScenesValidation-before-filament-20261221-r8.apk'
            if(Test-Path -LiteralPath $priorApk){throw 'Previous APK archive already exists'}
            $oldHash=(Get-FileHash -LiteralPath $apk).Hash
            Move-Item -LiteralPath $apk -Destination $priorApk
            if((Get-FileHash -LiteralPath $priorApk).Hash -ne $oldHash){throw 'Previous APK preservation failed'}
            @{path=$priorApk;sha256=$oldHash}|ConvertTo-Json | Set-Content (Join-Path $artifacts.FullName 'prior-apk.json')
        }
        $previous=Join-Path $PSScriptRoot 'android-filament-20261221-r7'
        $dag='Library/Bee/1300b0aESkipCompile.dag'
        if((Get-FileHash "$project/$dag").Hash -ne '232911E26056DD0F984E381F835FBFDAF02E2CD1AA56EA67266BC51B03494E80'){throw 'DAG drift'}
        if(!(Select-String -LiteralPath "$previous/build.log" -SimpleMatch $dag -Quiet)){throw 'Unknown DAG'}
        if((Get-Content "$previous/source-input.json" -Raw|ConvertFrom-Json).payloadFiles.sha256 -join ',' -ne ($frozen.sha256 -join ',')){throw 'Changed Android source'}
        $env:DOTNET_GCConserveMemory='9';$env:DOTNET_PROCESSOR_COUNT='1';$env:DOTNET_GCHeapHardLimit='88000000'
        try { & (Join-Path $workspace 'Reports/android-filament-20261221/db.ps1') -ProjectPath $project -DagPath $dag -MaximumDiskGrowthMiB 1024 -LogPath (Join-Path $artifacts.FullName 'prewarm.log') } finally { $env:DOTNET_GCConserveMemory=$null;$env:DOTNET_PROCESSOR_COUNT=$null;$env:DOTNET_GCHeapHardLimit=$null }
        $pre=Get-Content "$($artifacts.FullName)/prewarm.log.resources.json" -Raw|ConvertFrom-Json
        if($pre.exitCode -ne 0 -or $pre.guardStop){throw 'Prewarm failed'}
        return
    }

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
    if(!$Build -and (Test-Path $output)){Move-Item -LiteralPath $output -Destination $checkedOutput}
    if(!$Build -and (Test-Path $previousOutput)){Move-Item -LiteralPath $previousOutput -Destination $output}
    if($Build){"Fixture restored. Build evidence: $($artifacts.FullName)"}else{"Fixture restored. Review captures under $checkedOutput"}
}









