param([Parameter(Mandatory)][string]$Folder)
$ErrorActionPreference='Stop'
if((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt (3.2*1MB) -or (Get-PSDrive C).Free -lt 20GB -or (Get-PSDrive D).Free -lt 25GB){throw 'Managed test resources'}
$root=(Resolve-Path "$PSScriptRoot/../..").Path
. "$root/Tools/build_process_job.ps1"
$out=Get-Item -LiteralPath $Folder
$e='D:/Unity/Hub/Editor/6000.0.33f1/Editor/Data'
$m="$e/MonoBleedingEdge/lib/mono/4.5"
$mono="$e/MonoBleedingEdge/bin/mono.exe"
$unity="$e/Managed/UnityEngine"
$env:MONO_PATH=$unity
$checks=@()
function Invoke-JointRun([string]$name,[string]$exe,[string[]]$arguments){
 $p=Start-Process -FilePath $exe -ArgumentList $arguments -WorkingDirectory $out.FullName -WindowStyle Hidden -PassThru -RedirectStandardOutput "$out/$name.log" -RedirectStandardError "$out/$name.err"
 $job=[MagicMRBuildJob]::Attach($p)
 $clock=[Diagnostics.Stopwatch]::StartNew()
 $samples=@()
 try {
  do {
   $free=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB
   $p.Refresh()
   $samples+=@{time=$clock.Elapsed.TotalSeconds;ramGiB=$free;ws=$p.WorkingSet64}
   if($free -lt 3 -or $p.WorkingSet64 -gt 192MB -or $clock.Elapsed.TotalSeconds -gt 45 -or (Get-ChildItem $out -File|Measure-Object Length -Sum).Sum -gt 21MB){throw 'resource guard'}
  }while(!$p.WaitForExit(350))
  $p.WaitForExit()
  if($p.ExitCode){Get-Content "$out/$name.log","$out/$name.err" -First 4 | ForEach-Object {[Console]::Error.WriteLine($_)};throw "failed $name"}
  @{name=$name;exit=$p.ExitCode;samples=$samples}
 }finally{$job.Dispose()}
}
$checks+=Invoke-JointRun build "$e/NetCoreRuntime/dotnet.exe" @("$e/DotNetSdkRoslyn/csc.dll",'/nologo','/nostdlib','/parallel-','/langversion:latest','/out:probe.exe',"/r:$m/mscorlib.dll","/r:$m/Facades/netstandard.dll","/r:$m/System.dll","/r:$m/System.Core.dll","/r:$m/System.IO.Compression.dll","/r:$m/System.IO.Compression.FileSystem.dll","/r:$unity/UnityEngine.CoreModule.dll",'probe.cs','enum.cs','StudySpec.cs','TabletopHandSample.cs','TabletopGestureRules.cs')

$checks+=Invoke-JointRun replay $mono @('probe.exe','samples.tsv')
$checks|ConvertTo-Json -Depth 6|Set-Content "$out/guard.json"
