param([Parameter(Mandatory)][string]$RunId)
$ErrorActionPreference='Stop'
if($RunId -notmatch '^integrated-fef665da-r[0-9]+$' -or (Get-Process Unity -ErrorAction Ignore)){throw 'Check task'}
$p='D:/MagicMRSourceCandidate/20261120'
$d=$PSScriptRoot
$baseline="$d/../android-overflow-2b17e56a/before.json"
if((Get-FileHash $baseline).Hash -ne '35709960236B2EBC8A9D171E24792BE272FC5BE351A1D0D2E0F354EBC9C641F9'){throw 'Baseline drift'}
$before=Get-Content $baseline -Raw|ConvertFrom-Json -AsHashtable
$log=New-Item -ItemType Directory "$d/$RunId/generated"
foreach($k in @('Assets/XR/Resources/XRSimulationRuntimeSettings.asset','Assets/XR/UserSimulationSettings/Resources/XRSimulationPreferences.asset')){
    foreach($ext in '','.meta'){
        $tmp="$p/Assets/XR/Temp/"+(Split-Path $k -Leaf)+$ext
        if(Test-Path -LiteralPath $tmp){
            if((Test-Path -LiteralPath "$p/$k$ext") -or (Get-FileHash -LiteralPath $tmp).Hash -ne $before[$k+$ext]){throw 'XR file mismatch'}
            [void][IO.Directory]::CreateDirectory((Split-Path "$p/$k$ext"))
            Move-Item -LiteralPath $tmp -Destination "$p/$k$ext"
        }
    }
}
foreach($name in 'PerformanceTestRunInfo.json','PerformanceTestRunSettings.json'){
    foreach($ext in '','.meta'){
        $rel="Assets/Resources/$name$ext"
        if((Test-Path -LiteralPath "$p/$rel") -and !$before.ContainsKey($rel)){Move-Item -LiteralPath "$p/$rel" -Destination $log.FullName}
    }
}
$key='ProjectSettings/ProjectSettings.asset'
if((Get-FileHash "$p/$key").Hash -ne $before[$key]){
    if((Get-FileHash "$d/../android-flow-20261218/originalSettings/ProjectSettings.asset").Hash -ne $before[$key]){throw 'Backup drift'}
    Copy-Item -LiteralPath "$p/$key" -Destination $log.FullName
    Copy-Item -LiteralPath "$d/../android-flow-20261218/originalSettings/ProjectSettings.asset" -Destination "$p/$key"
}
foreach($dir in "$p/Assets/XR/Temp"){
    if((Test-Path -LiteralPath $dir) -and !(Get-ChildItem -LiteralPath $dir -Force)){Remove-Item -LiteralPath $dir}
}
"Restored $RunId"
