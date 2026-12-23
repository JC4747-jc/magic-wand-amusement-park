param([ValidatePattern('^r[1-9][0-9]*$')][string]$Tag='r1')
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/../..").Path
$config=Get-Content "$PSScriptRoot/live-input.json" -Raw | ConvertFrom-Json
if((Get-FileHash "$PSScriptRoot/live-input.json").Hash -ne '6d14d5848d0a5cb96454055afa6f6057318b8d33e0102bf733b56598b8fde665'){throw 'Live input list changed'}
$checkout=$config.checkout
$project='D:/MagicMRSourceCandidate/20261120'
$unity='D:/Unity/Hub/Editor/6000.0.33f1/Editor/Data'
$original="$checkout/.codex-tmp/local-fix/Editor-EditorChecks/candidate.rsp"
if((Get-FileHash $original).Hash -ne '243e5f1010f4b361ee1bcf87a3677892947f92f5facd7faa5ab9dcb6bd62ba7e'){throw 'Unexpected reference configuration'}
$inputs=[ordered]@{}
function Check-Input([string]$path,[string]$expected){
    $hash=(Get-FileHash -LiteralPath $path).Hash.ToLowerInvariant()
    if($expected -and $hash -ne $expected){throw "Drift: $path"}
    $inputs[$path]=$hash
}
$sources=@(foreach($item in $config.payloadFiles){
    if($item.path -notmatch '^Assets/(Editor/|TutorialInfo/Scripts/Editor/).*\.cs$'){continue}
    $path=if($item.path -eq 'Assets/Editor/CalibratedRoomMagicChainChecks.cs'){
        (Resolve-Path "$PSScriptRoot/../plant-live-2b17e56a/Shift.cs.txt").Path
    }else{Join-Path $checkout $item.path}
    Check-Input $path $item.sha256
    '"'+$path+'"'
})
if($sources.Count -ne 118 -or !($sources -match 'Shift\.cs\.txt')){throw 'Expected the live set, not the full checkout'}
$previous="$checkout/Reports/local-fix/Editor-EditorChecks/manifest.json"
Check-Input $previous '3e2ae6675b8aa949d37071acd782a3a35163da8886b176b958f67821271e8dfc'
$known=(Get-Content $previous -Raw|ConvertFrom-Json).files
$options=@(Get-Content $original | Where-Object {$_ -notmatch '\.cs"?$|^-(out|refout|pdb|doc|errorlog|generatedfilesout):'})
foreach($line in $options){
    if($line -notmatch '^-r:'){continue}
    $dep=$line.Substring(3).Trim('"')
    if(![IO.Path]::IsPathRooted($dep)){$dep=Join-Path $project $dep}
    $dep=[IO.Path]::GetFullPath($dep)
    $entry=@($known | Where-Object {[IO.Path]::GetFullPath($_.path) -eq $dep})
    if($entry.Count -ne 1){throw "Unexpected reference $dep"}
    Check-Input $dep $entry[0].sha256
}
if((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 3.2MB -or (Get-PSDrive C).Free -lt 20GB -or (Get-PSDrive D).Free -lt 25GB){throw 'Managed compile admission'}
if(Get-Process Unity,UnityShaderCompiler -ErrorAction Ignore){throw 'Wait for existing editor'}
. "$root/Tools/build_process_job.ps1"
$out=New-Item -ItemType Directory "$PSScriptRoot/managed-$Tag"
$scratch=New-Item -ItemType Directory "$root/.codex-tmp/integrated-fef665da/managed-$Tag"
$dll="$scratch/Assembly-CSharp-Editor.dll"
$response="$scratch/live.rsp"
[IO.File]::WriteAllLines($response,[string[]]($options+@('-out:"'+$dll+'"')+$sources),[Text.UTF8Encoding]::new($false))
Check-Input $response
Check-Input $PSCommandPath
Check-Input "$root/Tools/build_process_job.ps1"
$env:DOTNET_PROCESSOR_COUNT='1'
$samples=@()
$clock=[Diagnostics.Stopwatch]::StartNew()
$job=$null
$p=Start-Process -FilePath "$unity/NetCoreRuntime/dotnet.exe" -ArgumentList @("$unity/DotNetSdkRoslyn/csc.dll","@$response") -WorkingDirectory $project -WindowStyle Hidden -PassThru -RedirectStandardOutput "$out/compile.log" -RedirectStandardError "$out/compile.err"
try{
    $job=[MagicMRBuildJob]::Attach($p)
    do {
        $p.Refresh()
        $ram=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB
        $samples+=@{seconds=$clock.Elapsed.TotalSeconds;freeGiB=$ram;rssBytes=$p.WorkingSet64}
        if($ram -lt 3 -or $p.WorkingSet64 -gt 192MB -or $clock.Elapsed.TotalSeconds -gt 30 -or
            (Get-PSDrive C).Free -lt 20GB -or (Get-PSDrive D).Free -lt 25GB -or
            (Get-ChildItem $out,$scratch -File|Measure-Object Length -Sum).Sum -gt 4MB){throw 'Managed compilation guard'}
    }while(!$p.WaitForExit(350))
    $p.WaitForExit()
    if($p.ExitCode -ne 0){throw 'Compile failed: inspect compile.log'}
    foreach($path in $inputs.Keys){if((Get-FileHash $path).Hash -ne $inputs[$path]){throw "Changed during compilation: $path"}}
}finally{
    if($job){$job.Dispose()}elseif(!$p.HasExited){$p.Kill($true)}
    [ordered]@{exitCode=$p.ExitCode;samples=$samples;inputs=$inputs;sourceCount=$sources.Count;timestamp=(Get-Date -Format o);
        output=if(Test-Path $dll){(Get-FileHash $dll).Hash};log=(Get-FileHash "$out/compile.log").Hash;
        scope='Editor managed compile with live Shift fixture; not a Unity run'}|ConvertTo-Json -Depth 5|Set-Content "$out/manifest.json"
}
"PASS: $($sources.Count) live fixture Editor sources"
