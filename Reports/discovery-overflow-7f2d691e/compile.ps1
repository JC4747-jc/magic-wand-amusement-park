param([ValidateSet('Editor','Android')][string]$Profile='Editor',
      [ValidateSet('MagicMR','Application','EditorChecks')][string]$Target='MagicMR',
      [ValidatePattern('^[A-Za-z0-9_-]{1,70}$')][string]$RunId='discovery-overflow-7f2d691e',
      [ValidatePattern('^[A-Za-z0-9_-]{1,70}$')][string]$RuntimeRunId='plant-continuity-09ff4fab')
$ErrorActionPreference='Stop'
$evidenceRoot=(Resolve-Path (Join-Path $PSScriptRoot "../..")).Path
$root="D:/MagicMRSourceCandidate/20261120"
$kind=if($Profile -eq 'Editor'){'1300b0aE'}else{'1300b0aP'}
$assembly=switch($Target){'EditorChecks'{'Assembly-CSharp-Editor'}'Application'{'Assembly-CSharp'}default{'MagicMR'}}
if($Target -eq 'EditorChecks' -and $Profile -ne 'Editor'){throw 'Editor checks currently require the Editor configuration'}
$inputResponse=Join-Path $root "Library/Bee/artifacts/$kind.dag/$assembly.rsp"
$unityData='D:/Unity/Hub/Editor/6000.0.33f1/Editor/Data'
$runtime=Join-Path $unityData 'NetCoreRuntime/dotnet.exe'
$compiler=Join-Path $unityData 'DotNetSdkRoslyn/csc.dll'
$bucket=if($Target -ne 'MagicMR'){$Profile+'-'+$Target}else{$Profile}
$output=Join-Path $evidenceRoot ("Reports/"+$RunId+"/"+$bucket)
$scratch=Join-Path $evidenceRoot (".codex-tmp/"+$RunId+"/"+$bucket)
[void][IO.Directory]::CreateDirectory($output)
[void][IO.Directory]::CreateDirectory($scratch)
if((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt (3.2*1MB)){throw 'Need 3.2 GiB free RAM for lightweight managed compilation'}
if((Get-PSDrive C).Free -lt 20GB){throw 'C disk floor crossed'}
$relativeSource=switch($Target){'EditorChecks'{'Assets/Editor'}'Application'{'Assets/Scripts/Perception'}default{'Assets/Scripts/MagicMR'}}
$sourceRoot=Join-Path $root $relativeSource
$expectedDefinitions=if($Target -eq 'MagicMR'){1}else{0}
if(@(Get-ChildItem -LiteralPath $sourceRoot -Filter '*.asmdef' -Recurse -File).Count -ne $expectedDefinitions){throw 'Nested assembly definition requires a new source inventory'}
$manifest=Join-Path $evidenceRoot 'Reports/android-release-1f890086/candidate-input.json'
if((Get-FileHash $manifest).Hash -ne '10327eb3b4974735daa66240402e9ff938556d05363ffe984b5023f79e1ab3f4'){throw 'manifest drift'}
$base=Get-Content $manifest -Raw|ConvertFrom-Json
$checkout='C:/Users/Administrator/.codex/worktrees/mr-jc-review-20261214/magic-wand-amusement-park'
$lines=@(Get-Content -LiteralPath $inputResponse)
if(($lines -contains '-define:UNITY_EDITOR') -ne ($Profile -eq 'Editor') -or $lines -notcontains '-define:UNITY_ANDROID' -or ($Target -eq 'MagicMR' -and $lines -notcontains '-define:XR_HANDS_1_1_OR_NEWER')){throw 'Unexpected cached platform configuration'}
$otherSources=@($lines|Where-Object {$_ -match '\.cs"?$'}|ForEach-Object {$_.Trim('"').Replace('\','/')}|Where-Object {!$_.StartsWith($relativeSource+'/')})
$allowedExtra=switch($Target){
    'EditorChecks'{@('Assets/TutorialInfo/Scripts/Editor/ReadmeEditor.cs')}
    'Application'{@('Assets/CaptureDemoBootstrap.cs','Assets/CaptureTo2D.cs','Assets/ForestPreviewStation.cs',
        'Assets/ForestPreviewWalker.cs','Assets/SampleSceneDesktopPreview.cs','Assets/SeeThoughttest.cs',
        'Assets/Tests/ParkPlayModeChecks.cs','Assets/TutorialInfo/Scripts/Readme.cs')}
    default{@()}
}
if(@($otherSources|Where-Object {$_ -notin $allowedExtra}).Count){throw 'Unexpected additional/generated source: review source scope first'}
($base.payloadFiles|Where-Object path -eq 'Assets/Scripts/Perception/DiscoverySelection.cs').sha256='994ce8e755fb8a282f920da8e214637d056275d78315995e45f4d28c4534f575'
($base.payloadFiles|Where-Object path -eq 'Assets/Scripts/Perception/ParkSharedInterface.cs').sha256='73b311bc39856575754b505413864d89b646a26c003971ee9311f04872f85707'
$sources=@(foreach($f in $base.payloadFiles){
    $k=$f.path
    if($k -notlike "$relativeSource/*.cs" -and $k -notin $otherSources){continue}
    $path=foreach($dir in @($evidenceRoot,$checkout,$root)){
        $probe=Join-Path $dir $k
        if((Test-Path -LiteralPath $probe) -and (Get-FileHash -LiteralPath $probe).Hash -eq $f.sha256){$probe;break}
    }
    if(!$path){throw "No matching source $k"}
    if((Get-FileHash $path).Hash -ne $f.sha256){throw "source drift $k"}
    $path
})
if(!$sources.Count){throw 'No sources'}
if($Target -ne 'MagicMR'){
    $runtimeManifest=Get-Content -LiteralPath (Join-Path $evidenceRoot ("Reports/"+$RuntimeRunId+"/"+$Profile+"/manifest.json")) -Raw|ConvertFrom-Json
    if($runtimeManifest.exitCode -ne 0){throw 'Compile current MagicMR first'}
    foreach($f in $runtimeManifest.files){if((Get-FileHash -LiteralPath $f.path).Hash.ToLowerInvariant() -ne $f.sha256){throw 'Runtime candidate inputs changed; recompile affected target first'}}
    $freshRuntime=Join-Path $evidenceRoot (".codex-tmp/"+$RuntimeRunId+"/"+$Profile+"/MagicMR.ref.dll")
    $lines=@($lines|ForEach-Object {if($_ -match '^-r:"?.*[/\\]MagicMR(?:\.ref)?\.dll"?$'){'-r:"'+$freshRuntime+'"'}else{$_}})
}
if($Target -eq 'EditorChecks'){
    $freshApp=Join-Path $evidenceRoot (".codex-tmp/"+$RunId+"/Editor-Application/Assembly-CSharp.ref.dll")
    $app=Get-Content (Join-Path $evidenceRoot ("Reports/"+$RunId+"/Editor-Application/manifest.json")) -Raw|ConvertFrom-Json
    if($app.exitCode -ne 0){throw 'Compile application first'}
    foreach($f in $app.files){if((Get-FileHash $f.path).Hash -ne $f.sha256){throw 'Application inputs changed'}}
    $lines=@($lines|ForEach-Object {if($_ -match '^-r:"?.*[/\\]Assembly-CSharp(?:\.ref)?\.dll"?$'){'-r:"'+$freshApp+'"'}else{$_}})
    if(('-r:"'+$freshApp+'"') -notin $lines){throw 'missing app ref'}
    $sources=@($sources|Where-Object {[IO.Path]::GetFileNameWithoutExtension($_) -in @('ParkDestroyedTargetChecks','ParkContentBuilder','ParkGestureSafetyChecks','ParkSharedInteractionChecks','SharedInterfaceChecks','RightHandSpellVfxChecks','ParkRegressionChecks','TabletopGestureChecks')})
    if($sources.Count -ne 8){throw 'missing dependency'}
    $sources+=@(foreach($name in 'CalibratedParkReplayChecks','CalibratedRoomMagicChainChecks','CalibratedRoomMagicVariants'){if($name -eq "CalibratedRoomMagicChainChecks"){Join-Path $PSScriptRoot "Shift.cs.txt"}else{Join-Path $evidenceRoot "Assets/Editor/$name.cs"}})
}
$dependencies=@($lines|Where-Object {$_ -match '^-r:'}|ForEach-Object {$p=$_.Substring(3).Trim('"');if([IO.Path]::IsPathRooted($p)){$p}else{Join-Path $root $p}})
if($Target -ne 'MagicMR' -and $freshRuntime -notin $dependencies){throw 'missing runtime ref'}
$extraInput=if($Target -eq 'MagicMR'){@((Join-Path $sourceRoot 'MagicMR.asmdef'))}else{@()}
$trackedInputs=@($sources+$dependencies+@($inputResponse)+$extraInput|Sort-Object -Unique)
$hashes=@($trackedInputs|ForEach-Object {[ordered]@{path=$_;sha256=(Get-FileHash -LiteralPath $_).Hash.ToLowerInvariant()}})
$candidate=Join-Path $scratch ($assembly+'.dll')
$reference=Join-Path $scratch ($assembly+'.ref.dll')
$response=Join-Path $scratch 'candidate.rsp'
$options=@($lines|Where-Object {$_ -notmatch '\.cs"?$|^-(out|refout|pdb|doc|errorlog|generatedfilesout):|^-parallel'})
$options+=@('-out:"'+$candidate+'"','-refout:"'+$reference+'"','-parallel-')
$options+=@($sources|ForEach-Object {'"'+$_+'"'})
[IO.File]::WriteAllLines($response,[string[]]$options,[Text.UTF8Encoding]::new($false))
. (Join-Path $evidenceRoot 'Tools/build_process_job.ps1')
$p=$null;$job=$null;$stop=$null;$exitCode=$null;$samples=[Collections.Generic.List[object]]::new()
$clock=[Diagnostics.Stopwatch]::StartNew()
try{
    $p=Start-Process -FilePath $runtime -ArgumentList @(('"'+$compiler+'"'),('@"'+$response+'"')) -WorkingDirectory $root -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $output 'stdout.txt') -RedirectStandardError (Join-Path $output 'stderr.txt')
    $job=[MagicMRBuildJob]::Attach($p)
    try{$p.PriorityClass=[Diagnostics.ProcessPriorityClass]::BelowNormal}catch [InvalidOperationException] {if(!$p.HasExited){throw}}
    while(!$p.HasExited){
        $p.Refresh();$free=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB
        $samples.Add([ordered]@{elapsed=[Math]::Round($clock.Elapsed.TotalSeconds,2);rssMiB=[Math]::Round($p.WorkingSet64/1MB,2);freeRAMGiB=[Math]::Round($free,3)})
        if($free -lt 3){$stop='RAM floor';break}
        if($p.WorkingSet64 -gt 192MB){$stop='192 MiB compiler RSS cap';break}
        if($clock.Elapsed.TotalSeconds -gt 30){$stop='30 second compilation timeout';break}
        if((Get-PSDrive C).Free -lt 20GB){$stop='Disk floor';break}
        if((Get-Item -LiteralPath (Join-Path $output 'stdout.txt')).Length -gt 4MB){$stop='4 MiB diagnostic log cap';break}
        Start-Sleep -Milliseconds 1000
    }
    if($stop){$job.Dispose();$job=$null;$p.WaitForExit();throw $stop}
    $p.WaitForExit();$p.Refresh();$exitCode=$p.ExitCode
}finally{
    if($job){$job.Dispose()}
    [ordered]@{profile=$Profile;sampleScope='1-second sleeps plus query overhead; snapshots, not continuous peaks';elapsedSeconds=[Math]::Round($clock.Elapsed.TotalSeconds,2);guardStop=$stop;exitCode=$exitCode;samples=@($samples)}|ConvertTo-Json -Depth 5|Set-Content -LiteralPath (Join-Path $output 'resources.json')
}
foreach($f in $hashes){if((Get-FileHash -LiteralPath $f.path).Hash.ToLowerInvariant() -ne $f.sha256){throw ('Input changed during compile: '+$f.path)}}
[ordered]@{checkedAtUtc=[DateTime]::UtcNow.ToString('o');profile=$Profile;target=$Target;sourceCount=$sources.Count;referenceCount=$dependencies.Count;exitCode=$exitCode;scope='Selected manifest sources with plant candidate selection and UI overrides compiled with Unity Roslyn and cached platform configuration. EditorChecks binds the freshly compiled MagicMR reference. Output isolated. Not Unity import, full project compilation, Play Mode, render, native code, APK or PICO acceptance.';files=$hashes;responseSha256=(Get-FileHash -LiteralPath $response).Hash.ToLowerInvariant();candidateSha256=if($exitCode -eq 0){(Get-FileHash -LiteralPath $candidate).Hash.ToLowerInvariant()}else{$null}}|ConvertTo-Json -Depth 5|Set-Content -LiteralPath (Join-Path $output 'manifest.json')
if($exitCode -ne 0){throw ('Compiler failed: '+$exitCode+'; inspect bounded logs')}
'PASS: '+$Profile+' '+$Target+' managed compile; '+$sources.Count+' current sources; no Unity import/native build.'
