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
$proof=Join-Path $PSScriptRoot 'android-scroll-20261222-r4'
if((Get-FileHash "$proof/build.log").Hash -ne '68ddfac91be10436bea3a5a304b240ff3b9dee0d25fecb8543da9d19cec5c686' -or
   (Get-FileHash "$proof/source-input.json").Hash -ne '42110203748af1139b5cc91312e553a1840c16154ef8bfc70eb8463cbd0778db'){throw 'Preflight evidence changed'}
foreach($mark in 'PARK_NATURAL_MODEL_CHECKS_PASS','PARK_SHARED_INTERACTION_REGRESSION_PASS','PROJECT_SCENE_AUDIT_PASS','STEREO_INTEGRATION_CHECKS_PASS','F2G_POSE_CHECKS_PASS'){
 if(!(Select-String -LiteralPath "$proof/build.log" -Pattern "^$mark" -Quiet)){throw "Missing $mark"}
}
$checked=@((Get-Content "$proof/source-input.json" -Raw|ConvertFrom-Json).payloadFiles)
if($checked.Count -ne 1860 -or $paths.Count -ne 1860){throw 'Count drift'}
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
 $src=if($f.path -in $input.overlayPaths){Join-Path $workspace $f.path}else{Join-Path $project $f.path}
 if((Get-FileHash $src).Hash -ne $f.sha256){throw 'Editor input drift'}
 $raw=[IO.File]::ReadAllText($src)
 $marker=$checks[$f.path]
 if($raw.IndexOf($marker) -lt 0 -or $raw.IndexOf($marker) -ne $raw.LastIndexOf($marker)){throw 'Unknown build entry'}
 $dest=Join-Path $PSScriptRoot ((Split-Path $src -Leaf)+'.stage')
 $text=$raw.Replace($marker,'Debug.Log("ANDROID_PREFLIGHT_REUSED: 68DDFAC91BE1");')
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
$fallback=@('Assets/Editor/LighterSnapshotChecks.cs','Assets/Editor/RequestedInteractionChecks.cs','Assets/Editor/RequestedInteractionChecks.cs.meta','Assets/Scripts/MagicMR/BimanualScaleGesture.cs','Assets/Scripts/MagicMR/BimanualScaleGesture.cs.meta','Assets/Scripts/MagicMR/LighterModelSettings.cs','Assets/Scripts/MagicMR/LighterModelSettings.cs.meta','Assets/Tests.meta','Assets/Tests/ParkPlayModeChecks.cs','Assets/Tests/ParkPlayModeChecks.cs.meta','Assets/Tests/PlayMode.meta','Assets/Tests/PlayMode/ParkInteractionTests.asmdef','Assets/Tests/PlayMode/ParkInteractionTests.asmdef.meta','Assets/Tests/PlayMode/ParkInteractionTests.cs','Assets/Tests/PlayMode/ParkInteractionTests.cs.meta')
$payloadDelta=@(foreach($f in $frozen){
    $test=@($testFiles|Where-Object path -eq $f.path)
    $source=if($input.overridePaths.PSObject.Properties[$f.path]){Join-Path $workspace $input.overridePaths.($f.path)}elseif($staged.ContainsKey($f.path)){$staged[$f.path]}elseif($test.Count){$test[0].source}elseif($f.path -notin $fallback){Join-Path $workspace $f.path}else{Join-Path $project $f.path}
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
[GC]::Collect()
[GC]::WaitForPendingFinalizers()
Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public static class TrimThisLauncher { [DllImport("psapi.dll")] public static extern bool EmptyWorkingSet(IntPtr handle); }'
[void][TrimThisLauncher]::EmptyWorkingSet([Diagnostics.Process]::GetCurrentProcess().Handle)
for($wait=0;$wait -lt 45 -and (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 6MB;$wait++){Start-Sleep -Seconds 1}
if((Get-Process Unity -ErrorAction SilentlyContinue) -or (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 6MB){throw 'Wait for native Unity resources'}
$runId=if($Build){'android-scroll-20261222-r17'}else{'bridge-fronds-20261221-r14'}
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
            $priorApk=Join-Path (Split-Path $apk) 'AllScenesValidation-before-scroll-20261222-r17.apk'
            if(Test-Path -LiteralPath $priorApk){throw 'Previous APK archive already exists'}
            $oldHash=(Get-FileHash -LiteralPath $apk).Hash
            Move-Item -LiteralPath $apk -Destination $priorApk
            if((Get-FileHash -LiteralPath $priorApk).Hash -ne $oldHash){throw 'Previous APK preservation failed'}
            @{path=$priorApk;sha256=$oldHash}|ConvertTo-Json | Set-Content (Join-Path $artifacts.FullName 'prior-apk.json')
        }
        $launcher=Join-Path $artifacts.FullName 'build.ps1'
        $script=Get-Content (Join-Path $workspace 'Tools/build_android_bounded.ps1') -Raw
        $script=$script.Replace("(Join-Path `$PSScriptRoot 'build_process_ownership.ps1')","(Join-Path '$workspace/Tools' 'build_process_ownership.ps1')")
        $script=$script.Replace("(Join-Path `$PSScriptRoot 'build_process_job.ps1')","(Join-Path '$workspace/Tools' 'build_process_job.ps1')")
        $script=$script.Replace("(Resolve-Path -LiteralPath (Join-Path `$PSScriptRoot '..')).Path","'$project'")
        $script=$script.Replace('WaitForExit(5000)','WaitForExit(600)').Replace('Five-second snapshots','0.6-second wait between snapshots')
        $once=@'
    Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public static class RecastEditorPages { [DllImport("psapi.dll")] public static extern bool EmptyWorkingSet(IntPtr handle); }'
    $released=$false;$packed=$false;$midway=$false;$gradleTrim=$false;$gradleAt=$null
'@
        $hook=@'
        if($packed -and !$gradleTrim -and !$buildProcess.HasExited -and (Select-String -LiteralPath $LogPath -SimpleMatch 'DisplayProgressbar: Building Gradle project' -Quiet)){
            $gradleTrim=$true;$gradleAt=Get-Date
            $ok=[RecastEditorPages]::EmptyWorkingSet($buildProcess.Handle)
            Write-Output "Gradle trim PID=$($buildProcess.Id) success=$ok"
        }
        if($gradleAt -and ((Get-Date)-$gradleAt).TotalSeconds -gt 6 -and !$buildProcess.HasExited){
            $gradleAt=$null
            [void][RecastEditorPages]::EmptyWorkingSet($buildProcess.Handle)
            [void][RecastEditorPages]::EmptyWorkingSet([Diagnostics.Process]::GetCurrentProcess().Handle)
        }
        if($released -and !$midway -and !$buildProcess.HasExited -and (Select-String -LiteralPath $LogPath -SimpleMatch "Opening scene 'Assets/Scenes/MagicMR.unity'" -Quiet)){
            $midway=$true
            $ok=[RecastEditorPages]::EmptyWorkingSet($buildProcess.Handle)
            Write-Output "Mid-scene trim PID=$($buildProcess.Id) success=$ok"
        }
        if($released -and !$packed -and !$buildProcess.HasExited -and (Select-String -LiteralPath $LogPath -SimpleMatch 'DisplayProgressbar: Incremental Player Build' -Quiet)){
            $packed=$true
            $ok=[RecastEditorPages]::EmptyWorkingSet($buildProcess.Handle)
            Write-Output "Post-scene trim PID=$($buildProcess.Id) success=$ok"
        }
        if(!$released -and (Test-Path -LiteralPath $LogPath) -and (Select-String -LiteralPath $LogPath -SimpleMatch 'ANDROID_EDITOR_CACHE_RELEASE:' -Quiet)){
            $released=$true
            if(!$buildProcess.HasExited){
                $ok=[RecastEditorPages]::EmptyWorkingSet($buildProcess.Handle)
                Write-Output "Single editor working set trim PID=$($buildProcess.Id) success=$ok"
            }
        }
'@
        $script=$script.Replace('    $buildProcess = Start-Process', $once+[Environment]::NewLine+'    $buildProcess = Start-Process').Replace('        $compilerCount = 0',$hook+[Environment]::NewLine+'        $compilerCount = 0')
        [IO.File]::WriteAllText($launcher,$script.Replace("'-batchmode'","'-batchmode','-nographics','-memorysetup-bucket-allocator-block-count','2','-memorysetup-main-allocator-block-size','8388608','-shadercompiler-core-count','1'"))
        foreach($candidateFile in $frozen){
            if((Get-FileHash -LiteralPath (Join-Path $project $candidateFile.path)).Hash -ne $candidateFile.sha256){
                throw "Staged Android input differs: $($candidateFile.path)"
            }
        }
        $previous=Join-Path $PSScriptRoot 'android-scroll-20261222-r18'
        if((Get-Content "$previous/source-input.json" -Raw|ConvertFrom-Json).payloadFiles.sha256 -join ',' -ne ($checked.sha256 -join ',')){throw 'Changed Android source'}
        $pre=Get-Content "$previous/prewarm.log.resources.json" -Raw|ConvertFrom-Json
        if($pre.exitCode -ne 0 -or $pre.guardStop -or '36a2691e6efd18012b9a676c247c27fe4a7930553119b930613f70890f9bed34' -ne (Get-FileHash "$project/Library/Bee/Player0ca1829b.dag").Hash){throw 'Native build incomplete'}
        if(Get-Process Unity -ErrorAction SilentlyContinue){throw 'Another Unity job started before Android packing'}
        $cache=(Resolve-Path "$project/Library/PlayerDataCache").Path
        $keep=[IO.Path]::GetFullPath("$project/Library/PlayerDataCache-before-$runId")
        if($cache -ne 'D:\MagicMRSourceCandidate\20261120\Library\PlayerDataCache' -or (Test-Path $keep) -or (Get-Process Unity -ErrorAction Ignore) -or (Get-Item -LiteralPath $cache).LinkType){throw 'Check isolated cache path'}
        Move-Item -LiteralPath $cache -Destination $keep
        if($pre.dagSha256 -ne '36a2691e6efd18012b9a676c247c27fe4a7930553119b930613f70890f9bed34' -or (Get-FileHash $pre.target).Hash -ne 'c4ce0129198e927006bcdd237b9cbfbee45ead1d4d4e4718616a49fa89d47b30' -or (Get-FileHash "$project/Library/BuildPlayerData/Editor/TypeDb-All.json").Hash -ne 'd09f78cef21edcc8cf9fcf3d973c355b525e5e35de1b08f1330cabc6af87870f'){throw 'Native or type database drift'}
        if($env:_JAVA_OPTIONS){throw 'Do not override host JVM tuning'}
        $env:_JAVA_OPTIONS='-Xms16m -Xmx176m -Xss512k -XX:ReservedCodeCacheSize=64m -XX:MaxHeapFreeRatio=20 -XX:MinHeapFreeRatio=10 -XX:+UseSerialGC -XX:ActiveProcessorCount=2 -XX:TieredStopAtLevel=1'
        $env:DOTNET_GCHeapHardLimit='38000000';$env:DOTNET_GCConserveMemory='9';$env:DOTNET_PROCESSOR_COUNT='1'
        [GC]::Collect()
        [void][TrimThisLauncher]::EmptyWorkingSet([Diagnostics.Process]::GetCurrentProcess().Handle)
        for($wait=0;$wait -lt 45 -and (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 6MB;$wait++){Start-Sleep -Seconds 1}
        try { & $launcher -Variant AllScenes -BuildJobs 1 -MaximumDiskGrowthMiB 3072 -LogPath (Join-Path $artifacts.FullName 'build.log') } finally { $env:_JAVA_OPTIONS=$null;$env:DOTNET_GCConserveMemory=$null;$env:DOTNET_PROCESSOR_COUNT=$null }
        if(!(Test-Path -LiteralPath $apk -PathType Leaf)){throw 'Build reported no APK'}
        $unityData='D:/Unity/Hub/Editor/6000.0.26f1/Editor/Data'
        $structure=Join-Path $artifacts.FullName 'apk-structure.json'
        & 'D:/MagicMRTraining/yolo-cuda-20261118/venv/Scripts/python.exe' (Join-Path $workspace 'Tools/verify_android_artifacts.py') --unity-data $unityData --project-dir $project --variant AllScenes --require-insect-pixels --output $structure
        if($LASTEXITCODE){throw 'Android package structure failed verification'}
        $tool=Join-Path $unityData 'PlaybackEngines/AndroidPlayer/SDK/build-tools/34.0.0/zipalign.exe'
        & $tool -c 4 $apk *> (Join-Path $artifacts.FullName 'zipalign.log')
        if($LASTEXITCODE){throw 'APK zipalign verification failed'}
        $receipt=Join-Path $project '.codex-tmp/android-assets-AllScenesValidation.json'
        Copy-Item -LiteralPath $receipt -Destination (Join-Path $artifacts.FullName 'apk-source-assets.json')
        Move-Item -LiteralPath $apk -Destination (Join-Path $artifacts.FullName 'AllScenesValidation.apk')
    }else{
        & (Join-Path $workspace 'Tools/run_room_magic_review_bounded.ps1') -ProjectRoot $project -Check BridgeRoomChain -RunId $runId -ProjectInputManifest $fixtureReceipt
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









