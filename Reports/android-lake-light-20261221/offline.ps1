#Requires -Version 7.0
$ErrorActionPreference='Stop'
. "$PSScriptRoot/../../Tools/build_process_ownership.ps1"
. "$PSScriptRoot/../../Tools/build_process_job.ps1"
$project='D:/MagicMRSourceCandidate/20261120'
$gradle="$project/Library/Bee/Android/Prj/IL2CPP/Gradle"
$tools='D:/Unity/Hub/Editor/6000.0.26f1/Editor/Data/PlaybackEngines/AndroidPlayer'
$jar='D:/Unity/Hub/Editor/6000.0.33f1/Editor/Data/PlaybackEngines/AndroidPlayer/Tools/gradle/lib/gradle-launcher-8.4.jar'
$backend="$tools/OpenJDK/bin/java.exe"
$stage="$PSScriptRoot/android-lake-light-20261221-r14"
$LogPath="$stage/gradle"
$MaximumDiskGrowthMiB=1536
if((Get-Process Unity,java,bee_backend,il2cpp -ErrorAction Ignore) -or $env:_JAVA_OPTIONS){throw 'Check active build'}
if(!(Select-String -Path "$stage/build.log" -SimpleMatch 'assembleRelease' -Quiet)){throw 'No Unity export'}
$apk="$gradle/launcher/build/outputs/apk/release/launcher-release.apk"
if((Test-Path $apk) -or (Test-Path "$stage/AllScenesValidation.apk")){throw 'Preserve earlier APK'}
if((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB -lt 6){throw 'Need at least 6 GiB free RAM before offline codegen'}
$drive=[IO.DriveInfo]::new([IO.Path]::GetPathRoot($project));if($drive.AvailableFreeSpace -lt 20GB){throw 'Project disk below 20 GiB'}
if(-not $LogPath){$LogPath=Join-Path $project '.codex-tmp/android-codegen'}
$LogPath=[IO.Path]::GetFullPath($LogPath);New-Item -ItemType Directory -Force -Path ([IO.Path]::GetDirectoryName($LogPath))|Out-Null
$stdout=$LogPath+'.stdout.log';$stderr=$LogPath+'.stderr.log'
$worker=$null;$job=$null;$guardStop=$null;$started=Get-Date;$initialDisk=$drive.AvailableFreeSpace
$samples=[Collections.Generic.List[object]]::new()
try{
    $env:_JAVA_OPTIONS='-Xms16m -Xmx512m -Xss512k -XX:ReservedCodeCacheSize=64m -XX:MaxMetaspaceSize=512m -XX:+UseSerialGC -XX:ActiveProcessorCount=2 -Djava.util.concurrent.ForkJoinPool.common.parallelism=1 -XX:TieredStopAtLevel=1'
    $worker=Start-Process -FilePath $backend -ArgumentList @('-classpath', $jar,'org.gradle.launcher.GradleMain','--offline','--no-daemon','--max-workers=1','assembleRelease') -WorkingDirectory "$gradle/launcher" -RedirectStandardOutput $stdout -RedirectStandardError $stderr -WindowStyle Hidden -PassThru
    $job=[MagicMRBuildJob]::Attach($worker)
    while(-not $worker.WaitForExit(1000)){
        $free=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB
        $owned=@(Get-OwnedBuildProcesses -Processes @(Get-CimInstance Win32_Process) -RootProcessId $worker.Id -RootCreationTime $worker.StartTime)
        $rssMiB=($owned|Measure-Object WorkingSetSize -Sum).Sum/1MB
        $growthMiB=($initialDisk-$drive.AvailableFreeSpace)/1MB
        $samples.Add([pscustomobject]@{elapsed=[math]::Round(((Get-Date)-$started).TotalSeconds,1);freeRAMGiB=[math]::Round($free,3);ownedRSSMiB=[math]::Round($rssMiB,2);diskGrowthMiB=[math]::Round($growthMiB,2)})
        if($free -lt 3){$guardStop='Host RAM below 3 GiB'}
        elseif($rssMiB -gt 8192){$guardStop='Owned Gradle RSS above 8 GiB'}
        elseif($drive.AvailableFreeSpace -lt 20GB){$guardStop='Project disk below 20 GiB'}
        elseif($growthMiB -gt $MaximumDiskGrowthMiB){$guardStop='Offline Gradle additional disk budget exceeded'}
        elseif(((Get-Item -LiteralPath $stdout,$stderr)|Measure-Object Length -Sum).Sum -gt 16MB){$guardStop='Offline Gradle log budget exceeded'}
        elseif(((Get-Date)-$started).TotalSeconds -gt 1200){$guardStop='20-minute Gradle budget exhausted'}
        if($guardStop){$worker.Kill($true);break}
    }
    $worker.WaitForExit();$worker.Refresh()
    [pscustomobject]@{exitCode=$worker.ExitCode;guardStop=$guardStop;samples=$samples}|ConvertTo-Json -Depth 5|Set-Content "$LogPath.resources.json"
    if($guardStop -or $worker.ExitCode -ne 0 -or !(Test-Path $apk)){throw 'Offline Gradle failed'}
    Copy-Item -LiteralPath $apk -Destination "$stage/AllScenesValidation.apk"
    Get-FileHash "$stage/AllScenesValidation.apk"
}finally{$env:_JAVA_OPTIONS=$null;if($job){$job.Dispose()}}
