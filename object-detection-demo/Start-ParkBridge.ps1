# Start the standard PICF service for a local client or adb reverse tcp:5005 tcp:5005.
[CmdletBinding()]
param(
    [ValidateSet('room','plant','pet','tree','bugs','statue','none')][string]$Prewarm = 'room',
    [string]$Python = $env:MAGICMR_PYTHON,
    [ValidateSet('cpu','auto','cuda')][string]$Device = 'cpu',
    [string]$Profiles
)
$ErrorActionPreference = 'Stop'
if (!$Python) {
    $venv = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
    $Python = if (Test-Path -LiteralPath $venv) { $venv } else { (Get-Command python.exe -CommandType Application | Select-Object -First 1).Source }
}
$opts = @('--host','127.0.0.1','--headless','--device',$Device)
if ($Prewarm -ne 'none') { $opts += @('--prewarm-scene',$Prewarm.ToLowerInvariant()) }
if ($Profiles) {
    $file = Get-Item -LiteralPath $Profiles -ErrorAction Stop
    if ($file -isnot [System.IO.FileInfo]) { throw 'Expected a local profile JSON file' }
    $opts += @('--profiles', $file.FullName)
}
$old = @{}
try {
    foreach ($key in 'OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','YOLO_OFFLINE') {
        $old[$key] = [Environment]::GetEnvironmentVariable($key)
        [Environment]::SetEnvironmentVariable($key, $(if ($key -eq 'YOLO_OFFLINE') {'true'} else {'1'}))
    }
    & $Python -B -u -X utf8 (Join-Path $PSScriptRoot 'tcp_server.py') @opts
    if ($LASTEXITCODE -ne 0) { throw "Park Bridge exited with code $LASTEXITCODE" }
} finally {
    foreach ($key in $old.Keys) { [Environment]::SetEnvironmentVariable($key,$old[$key]) }
}
