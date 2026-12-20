param([switch]$ExpectBaselineFailure)
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$output=Join-Path $root 'Reports/park-circle-20261221'
[void][IO.Directory]::CreateDirectory($output)
$engine='D:/Unity/Hub/Editor/6000.0.33f1/Editor/Data/Managed/UnityEngine/UnityEngine.CoreModule.dll'
$rules=Join-Path $root 'Assets/Scripts/MagicMR/TabletopGestureRules.cs'
$spec=Join-Path $root 'Assets/Scripts/MagicMR/StudySpec.cs'
$reality=Get-Content -LiteralPath (Join-Path $root 'Assets/Scripts/MagicMR/RealityEditor.cs') -Raw
$enum=[regex]::Match($reality,'public enum EditDimension\s*\{[^}]+\}').Value
if(!$enum){throw 'EditDimension source not found'}
$sample=Get-Content -LiteralPath (Join-Path $root 'Assets/Scripts/MagicMR/TabletopHandSample.cs') -Raw
$finite=[regex]::Match($sample,'public static bool Finite\(Vector3 p\)=>[^;]+;').Value
if(!$finite){throw 'Finite-vector dependency source not found'}
$tmp=Join-Path $env:TEMP ('magicmr-circle-'+[guid]::NewGuid().ToString('N')+'.cs')
$harness=@'
using System;
using System.Collections.Generic;
using UnityEngine;
namespace MagicMR {
ENUM_SOURCE
// Narrow dependency shim: exact Finite method from production TabletopHandSample.
// XR sampling, native engine, scene wiring and controller actions are NOT tested.
public struct TabletopHandSample { FINITE_SOURCE }
public static class ParkCircleProbe {
    static string Trace(bool park, float duration, int plane=0, float radius=.05f, float ratio=1, bool gap=false, int direction=1, float arc=1, int frames=60) {
        var rules=new TabletopGestureRules(park);
        for(int i=0;i<=frames;i++){
            float t=i/(float)frames;
            float angle=direction*t*arc*2*Mathf.PI;
            var tip=Vector3.right*(radius*Mathf.Cos(angle))+(plane==0?Vector3.up:Vector3.forward)*(radius*ratio*Mathf.Sin(angle));
            var d=rules.Step(new TabletopGestureRules.Sample{time=t*duration+((gap && i>=frames/2)?.16f:0),pinch=.09f,pointing=true,index=tip});
            if(d!=EditDimension.None)return d.ToString();
        }
        return "None";
    }
    public static string[] Run() {
        var cases=new List<string>();
        void Check(string label,string got,string expected){
            cases.Add((got==expected?"PASS":"FAIL")+": "+label+" got "+got+" expected "+expected);
        }
        Check("Park stale 2.95 second loop",Trace(true,2.95f),"None");
        Check("Park narrow 2.8 aspect ellipse",Trace(true,1,ratio:1/2.8f),"None");
        Check("legacy 2.95 second loop unchanged",Trace(false,2.95f),"Agency");
        foreach(int plane in new[]{0,1})foreach(int dir in new[]{1,-1})foreach(int hz in new[]{30,60,90}){
            string label=$"plane={plane} dir={dir} rate={hz} ";
            Check(label+"normal",Trace(true,1,plane,direction:dir,frames:hz),"Agency");
            Check(label+"slow",Trace(true,2.48f,plane,direction:dir,frames:hz*5/2),"Agency");
            Check(label+"over window",Trace(true,2.95f,plane,direction:dir,frames:hz*3),"None");
            Check(label+"partial",Trace(true,1,plane,direction:dir,arc:.62f,frames:hz),"None");
            Check(label+"lost",Trace(true,1,plane,direction:dir,gap:true,frames:hz),"None");
            Check(label+"tiny",Trace(true,1,plane,.01f,direction:dir,frames:hz),"None");
        }
        var cooldown=new TabletopGestureRules(true);
        for(int n=0;n<3;n++){
            float start=n==0?0:n==1?.4f:.8f;
            cooldown.Step(new TabletopGestureRules.Sample{time=start,pinch=.02f});
            if(n==0) cooldown.Interrupt();
            var d=cooldown.Step(new TabletopGestureRules.Sample{time=start+.06f,pinch=.09f,open=true});
            Check("interrupt and release "+n,d.ToString(),n==1?"Appearance":"None");
            cooldown.Interrupt();
        }
        return cases.ToArray();
    }
}
}
'@.Replace('ENUM_SOURCE',$enum).Replace('FINITE_SOURCE',$finite)
try {
    [IO.File]::WriteAllText($tmp,$harness)
    Add-Type -Path $engine
    Add-Type -Path @($rules,$spec,$tmp) -ReferencedAssemblies @($engine,'System.Collections','System.Runtime','netstandard')
    $cases=@([MagicMR.ParkCircleProbe]::Run())
    $failed=@($cases|Where-Object {$_ -like 'FAIL:*'}).Count
    $record=[ordered]@{checkedAtUtc=[DateTime]::UtcNow.ToString('o');scope='Production TabletopGestureRules and StudySpec compiled against installed UnityEngine math; only exact Finite method/enum extracted as dependencies. Not Unity Editor, XR, scene, Android or PICO acceptance.';rulesSha256=(Get-FileHash -LiteralPath $rules).Hash.ToLowerInvariant();specSha256=(Get-FileHash -LiteralPath $spec).Hash.ToLowerInvariant();failed=$failed;cases=$cases}
    $name=if($ExpectBaselineFailure){'baseline.json'}else{'standalone.json'}
    $record|ConvertTo-Json -Depth 4|Set-Content -LiteralPath (Join-Path $output $name) -Encoding utf8
    $cases|Where-Object {$_ -like "FAIL:*"}|Select-Object -First 4
    "cases=$($cases.Count) failed=$failed"
    if($ExpectBaselineFailure){if(!$failed){throw 'Expected failing baseline was not reproduced'}}elseif($failed){throw "$failed timing cases failed"}
} finally {if(Test-Path -LiteralPath $tmp){Remove-Item -LiteralPath $tmp}}
