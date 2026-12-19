[CmdletBinding()]
param([Parameter(Mandatory=$true)][ValidatePattern('^six-win-compare-[a-z0-9-]{4,48}$')][string]$RunId,
      [switch]$PetPair,
      [switch]$BugAudit,
      [switch]$TrainAudit,
      [switch]$LimitAudit,
      [switch]$DenseAudit,
      [switch]$PlantTargets,
      [switch]$RoomScale,
      [switch]$DiningFit,
      [switch]$Detail18,
      [switch]$Seats17,
      [switch]$Wood8,
      [switch]$Table9,
      [switch]$Edge11,
      [switch]$Seats960,
      [switch]$NativeSeats,
      [switch]$CheckOnly)
$ErrorActionPreference='Stop'
if($Edge11 -and ($Table9 -or $Wood8 -or $Detail18 -or $Seats17 -or $RoomScale -or $PetPair -or $BugAudit -or $TrainAudit)){throw 'Choose one comparison worker'}
if($Table9 -and ($Wood8 -or $Detail18 -or $Seats17 -or $RoomScale -or $PetPair -or $BugAudit -or $TrainAudit)){throw 'Choose one comparison worker'}
if($Seats960 -and !$Seats17){throw 'Seats960 requires Seats17'}
if($Wood8 -and ($Detail18 -or $Seats17 -or $RoomScale -or $PetPair -or $BugAudit -or $TrainAudit)){throw 'Choose one comparison worker'}
if($NativeSeats -and !$Seats960){throw 'NativeSeats requires Seats960'}
if(($Detail18 -and $Seats17) -or (($Detail18 -or $Seats17) -and ($RoomScale -or $PetPair -or $BugAudit -or $TrainAudit))){throw 'Choose one comparison worker'}
if($DiningFit -and !$RoomScale){throw 'DiningFit requires RoomScale'}
if($RoomScale -and ($PetPair -or $BugAudit -or $TrainAudit)){throw 'Choose one comparison worker'}
if($PlantTargets -and !$DenseAudit){throw 'PlantTargets requires DenseAudit'}
if($LimitAudit -and !$TrainAudit){throw 'LimitAudit requires TrainAudit'}
if($DenseAudit -and (!$TrainAudit -or $LimitAudit)){throw 'DenseAudit requires TrainAudit alone'}
if(($PetPair -and $BugAudit) -or ($TrainAudit -and ($PetPair -or $BugAudit))){throw 'Choose one comparison worker'}
$Experiment='six-compare'
$taskEpochs=0
$taskRoot=Split-Path $PSScriptRoot -Parent
$taskPython='D:/MagicMRTraining/yolo-cuda-20261118/venv/Scripts/python.exe'
$taskReport=Join-Path $taskRoot ('Reports/'+$RunId)
$taskRun=Join-Path 'D:/MagicMRTraining/yolo-cuda-20261118/runs' $RunId
$taskArtifacts=Join-Path $taskRoot ('.codex-tmp/yolo-training/artifacts/'+$RunId)
if(!(Test-Path -LiteralPath $taskPython)){throw 'Verified isolated CUDA Python missing'}
if(Test-Path -LiteralPath $taskReport){throw 'Report exists; inspect prior status/handle before any new run'}
$taskFree=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB
$taskDiskOk=(Get-PSDrive C).Free -ge 20GB -and (Get-PSDrive D).Free -ge 25GB
$taskEditors=@(Get-CimInstance Win32_Process -Filter "Name='Unity.exe' OR Name='blender.exe'" | Where-Object {$_.Name -eq 'blender.exe' -or $_.CommandLine -match '(?i)[/\\]Editor[/\\]Unity.exe'})
$taskSmi=& nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits
if($LASTEXITCODE -ne 0){throw 'Cannot establish actual GPU headroom'}
$taskGpuMiB=[double](@($taskSmi)[0].Trim())
$taskAdmitted=$taskFree -ge 6 -and $taskGpuMiB -ge 4096 -and $taskDiskOk -and $taskEditors.Count -eq 0
[void][IO.Directory]::CreateDirectory($taskReport)
[ordered]@{checkedAtUtc=[datetime]::UtcNow.ToString('o');runId=$RunId;mode=$(if($CheckOnly){'CHECK_ONLY_NO_TRAINING'}else{'VALIDATION_ADMISSION'});freeRAMGiB=[math]::Round($taskFree,3);gpuFreeMiB=$taskGpuMiB;diskFloorsPassed=$taskDiskOk;unityOrBlenderEditorCount=$taskEditors.Count;admittedForActualTraining=$taskAdmitted;trainingStarted=$false;lighterTrainingExcluded=$true;limits=@{initialRAMGiB=6;initialGPUFreeMiB=4096;freeRAMGiB=3;gpuFreeMiB=1024;treeRSSMiB=3072;runMiB=128;artifactsMiB=64;logsMiB=8;outerSeconds=960;workerSeconds=900;epochs=$taskEpochs;batch=1;workers=0}} | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $taskReport 'preflight.json') -Encoding utf8
if($CheckOnly){Write-Output ('Read-only admission check complete; admitted='+$taskAdmitted+'; no model/import/optimizer started.');return}
if(!$taskAdmitted){throw 'Training admission blocked: need 6 GiB RAM, 4 GiB GPU free, disk floors, and no open Unity/Blender editors; existing processes are not stopped'}
if((Test-Path -LiteralPath $taskRun) -or (Test-Path -LiteralPath $taskArtifacts)){throw 'Candidate output already exists; never resume/repeat without review'}
$taskLockFolder=Join-Path $taskRoot '.codex-tmp/yolo-training'
[void][IO.Directory]::CreateDirectory($taskLockFolder)
$taskLock=[IO.File]::Open((Join-Path $taskLockFolder 'statue-training.lock'),[IO.FileMode]::OpenOrCreate,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
. (Join-Path $taskRoot 'Tools/build_process_job.ps1')
$taskRelative=if($RoomScale){'Tools/room_scale_dev.py'}elseif($PetPair){'Tools/compare_pet_dev.py'}elseif($BugAudit){'Tools/compare_bug_dev.py'}elseif($TrainAudit){'Tools/compare_train_dev.py'}else{'Tools/compare_six_dev.py'}
if($Detail18 -or $Seats17 -or $Wood8 -or $Table9 -or $Edge11){$taskRelative='Tools/detail_probe.py'}
$taskRunner=Join-Path $taskRoot $taskRelative
$taskRunnerHash=(Get-FileHash -LiteralPath $taskRunner).Hash.ToLowerInvariant()
$taskAdmission=Join-Path $taskReport 'admission.json'
$taskNonce=[guid]::NewGuid().ToString('N')
$taskP=$null;$taskJob=$null;$taskStop=$null;$taskExit=$null;$taskReceiptIssued=$false;$taskClock=[Diagnostics.Stopwatch]::StartNew();$taskSamples=[Collections.Generic.List[object]]::new()
try {

    $taskArgs=@('-B',$taskRelative,'--run-id',$RunId,'--epochs',$taskEpochs,'--admission',('"'+$taskAdmission+'"'),'--nonce',$taskNonce,'--experiment',$Experiment)
    if($LimitAudit){$taskArgs+='--limit-audit'}
    if($Seats17){$taskArgs+='--seats17'}
    if($Wood8){$taskArgs+='--wood8'}
    if($Table9){$taskArgs+='--table9'}
    if($Edge11){$taskArgs+='--edge11'}
    if($Seats960){$taskArgs+='--seats960'}
    if($NativeSeats){$taskArgs+='--native-seats'}
    if($DenseAudit){$taskArgs+='--dense-audit'}
    if($PlantTargets){$taskArgs+='--plant-targets'}
    if($DiningFit){$taskArgs+='--dining-fit'}
    $taskP=Start-Process -FilePath $taskPython -ArgumentList $taskArgs -WorkingDirectory $taskRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $taskReport 'stdout.txt') -RedirectStandardError (Join-Path $taskReport 'stderr.txt')
    $taskJob=[MagicMRBuildJob]::Attach($taskP)
    if(!$taskJob.Contains($taskP)){throw 'Worker Job membership not established; do not issue admission'}
    $taskReadyPath=[IO.Path]::ChangeExtension($taskAdmission,'worker.json')
    $taskReadyClock=[Diagnostics.Stopwatch]::StartNew();$taskReady=$null
    while($taskReadyClock.Elapsed.TotalSeconds -lt 8){
        if(Test-Path -LiteralPath $taskReadyPath){
            if((Get-Item -LiteralPath $taskReadyPath).Length -gt 16384){throw 'Oversized worker ready receipt'}
            try{$taskReady=Get-Content -LiteralPath $taskReadyPath -Raw -Encoding utf8|ConvertFrom-Json;break}catch{}
        }
        $taskP.Refresh();if($taskP.HasExited){throw 'Worker exited before actual PID handshake'}
        Start-Sleep -Milliseconds 50
    }
    if(!$taskReady -or $taskReady.nonce -ne $taskNonce -or $taskReady.runner_sha256 -ne $taskRunnerHash){throw 'Actual worker nonce/source handshake failed'}
    $taskActualWorker=[Diagnostics.Process]::GetProcessById([int]$taskReady.pid)
    if(!$taskJob.Contains($taskActualWorker)){throw 'Actual interpreter does not belong to this exact owned Job'}
    $taskReceipt=[ordered]@{run_id=$RunId;experiment=$Experiment;nonce=$taskNonce;pid=[int]$taskActualWorker.Id;launcher_pid=$taskP.Id;runner_sha256=$taskRunnerHash;created_unix=[DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()/1000;fixed_epochs=20;requested_epochs=$taskEpochs;owned_job_attached=$true;lighter_training_excluded=$true;initial_free_ram_bytes=[math]::Floor($taskFree*1GB);initial_gpu_free_bytes=[math]::Floor($taskGpuMiB*1MB)}
    $taskTemp=$taskAdmission+'.tmp';$taskReceipt|ConvertTo-Json|Set-Content -LiteralPath $taskTemp -Encoding utf8;Move-Item -LiteralPath $taskTemp -Destination $taskAdmission
    $taskReceiptIssued=$true
    while(!$taskP.HasExited){
        $taskAvailable=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB
        $taskAll=@(Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'"|Select-Object ProcessId,ParentProcessId)
        $taskIds=[Collections.Generic.HashSet[int]]::new();[void]$taskIds.Add($taskP.Id)
        do{$taskAdded=$false;foreach($child in $taskAll){if($taskIds.Contains([int]$child.ParentProcessId)-and $taskIds.Add([int]$child.ProcessId)){$taskAdded=$true}}}while($taskAdded)
        $taskRss=0;foreach($taskId in $taskIds){try{$taskRss+=[Diagnostics.Process]::GetProcessById($taskId).WorkingSet64/1MB}catch{}}
        $taskRunBytes=0;$taskArtifactBytes=0;$taskLogBytes=0
        if(Test-Path $taskRun){$taskRunBytes=(Get-ChildItem -LiteralPath $taskRun -Recurse -File|Measure-Object Length -Sum).Sum}
        if(Test-Path $taskArtifacts){$taskArtifactBytes=(Get-ChildItem -LiteralPath $taskArtifacts -Recurse -File|Measure-Object Length -Sum).Sum}
        foreach($taskName in @('stdout.txt','stderr.txt')){$taskPath=Join-Path $taskReport $taskName;if(Test-Path $taskPath){$taskLogBytes+=(Get-Item -LiteralPath $taskPath).Length}}
        $taskSamples.Add([ordered]@{seconds=[math]::Round($taskClock.Elapsed.TotalSeconds,2);freeRAMGiB=[math]::Round($taskAvailable,3);ownedTreeRSSMiB=[math]::Round($taskRss,2);runBytes=$taskRunBytes;artifactBytes=$taskArtifactBytes;outerLogBytes=$taskLogBytes})
        if($taskAvailable -lt 3 -or $taskRss -gt 3072 -or $taskRunBytes -gt 128MB -or $taskArtifactBytes -gt 64MB -or $taskLogBytes -gt 8MB -or (Get-PSDrive C).Free -lt 20GB -or (Get-PSDrive D).Free -lt 25GB -or $taskClock.Elapsed.TotalSeconds -gt 960){$taskStop='Windows training resource/deadline guard';break}
        Start-Sleep -Seconds 2
    }
    if($taskStop){$taskJob.Dispose();$taskJob=$null;$taskP.WaitForExit()}else{$taskP.WaitForExit();$taskP.Refresh();$taskExit=$taskP.ExitCode}
} finally {
    if($taskJob){$taskJob.Dispose()}
    elseif($taskP -and !$taskReceiptIssued){
        # Before admission the owned worker can only wait/read stdlib checks;
        # an attachment failure must not leave that unadmitted worker alive.
        $taskP.Refresh()
        if(!$taskP.HasExited){$taskP.Kill();$taskP.WaitForExit()}
    }
    $taskLock.Dispose()
    [ordered]@{runId=$RunId;exitCode=$taskExit;guardStop=$taskStop;runnerSha256=$taskRunnerHash;launcherSha256=(Get-FileHash -LiteralPath $PSCommandPath).Hash.ToLowerInvariant();seconds=[math]::Round($taskClock.Elapsed.TotalSeconds,2);samples=$taskSamples.ToArray();scope='Owned Job cleanup, 2-second host/tree/file snapshots plus query overhead, worker GPU/callback checks; no hard RSS memory limit or continuous peak claim';trainingAttempted=$false;acceptedForDeployment=$false} | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $taskReport 'resources.json') -Encoding utf8
}
if($taskStop -or $taskExit -ne 0){throw 'Training failed/stopped; preserve run/checkpoints/logs and inspect before choosing new parameters or retrying'}
$taskResult=Get-Content -LiteralPath (Join-Path $taskArtifacts 'report.json') -Raw -Encoding utf8|ConvertFrom-Json
$taskExpectedStatus='COMPARED_DEVELOPMENT_ONLY'
if($taskResult.status -ne $taskExpectedStatus -or $taskResult.accepted_for_deployment){throw 'Unexpected candidate status; no deployment approval'}
Write-Output 'Fixed Windows validation experiment completed; candidate only, no device/deployment acceptance.'



