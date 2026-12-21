param([Parameter(Mandatory)][string]$RunId)
$ErrorActionPreference='Stop'
if($RunId -notmatch '^android-stereo-light-20261221-r[0-9]+$' -or (Get-Process Unity -ErrorAction Ignore)){throw 'Check task'}
$p='D:/MagicMRSourceCandidate/20261120'
$d=$PSScriptRoot
$before=Get-Content "$d/before.json" -Raw|ConvertFrom-Json -AsHashtable
$log=New-Item -ItemType Directory "$d/$RunId/generated"
foreach($k in @('Assets/XR/Resources/XRSimulationRuntimeSettings.asset','Assets/XR/UserSimulationSettings/Resources/XRSimulationPreferences.asset')){
    foreach($ext in '','.meta'){
        $tmp="$p/Assets/XR/Temp/"+(Split-Path $k -Leaf)+$ext
        if(Test-Path -LiteralPath $tmp){
            if((Test-Path -LiteralPath "$p/$k$ext") -or (Get-FileHash -LiteralPath $tmp).Hash -ne $before[$k+$ext]){throw 'XR file mismatch'}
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

