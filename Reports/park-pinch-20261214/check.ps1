param([switch]$Baseline)
$ErrorActionPreference='Stop'
$d='Assets/Scripts/MagicMR'
$lib='D:/Unity/Hub/Editor/6000.0.33f1/Editor/Data/Managed/UnityEngine/UnityEngine.CoreModule.dll'
Add-Type -Path $lib
$src=if($Baseline){(git show "aa8cbe11:$d/ParkController.cs") -join [Environment]::NewLine}else{Get-Content "$d/ParkController.cs" -Raw}
$start=$src.IndexOf('public EditDimension ProcessHandSample(')
$body=$src.Substring($start,$src.IndexOf('#if XR_HANDS_1_1_OR_NEWER',$start)-$start)
$types=foreach($name in 'StudySpec','TabletopHandSample','TabletopGestureRules'){
 (Get-Content "$d/$name.cs" -Raw) -replace '(?m)^using [^;]+;',''
}
$enum=[regex]::Match((Get-Content "$d/RealityEditor.cs" -Raw),'public enum EditDimension[^}]+}').Value
$code=@"
using UnityEngine;
using System.Collections.Generic;
$($types -join [Environment]::NewLine)
namespace MagicMR {
$enum
public class Probe {
 class Target {public bool tracked=true; public static implicit operator bool(Target t)=>t!=null;public void Preview(Vector3 a,bool b){} public void FollowRoomPhotoPalm(Vector3 p){}}
 Target selected=new Target();
 List<Transform> buttons=new List<Transform>();int[] buttonActions=new int[0];
 bool FitConfirmationPending=false, PlaneConfirmationPending=true, rightHandUiCapture=false, pinchHeld=false, fistHeld=false,requireGestureRelease=false;
 $([regex]::Match($src,'bool waitForPinchRelease;').Value)
 float lastHandSampleAt=-1;
 EditDimension LastRecognizedDimension;
 bool LastMagicAccepted;
 TabletopGestureRules rules=new TabletopGestureRules(); GestureReachWindow gestureReach=new GestureReachWindow();
 void ResetHandState(bool x){pinchHeld=false;requireGestureRelease=true;rules.Reset();gestureReach.Reset();}
 void ResetHandInteraction()=>ResetHandState(true);
 int hits;
 void Menu(int a,Vector3 v){hits++;}
 void ConfirmFit(Vector3 v,bool b){hits++;}
 void ConfirmManualPlane(Vector3 v,bool b){hits++;}
 void Point(Vector3 a,Vector3 b,bool c){hits++;}
 EditDimension ProcessMagicSample(TabletopHandSample f,bool b)=>EditDimension.None;
 $body
 float t=0;
 void Feed(float mm,bool fresh=true,bool ui=false){
  rightHandUiCapture=ui;t+=.02f;
  ProcessHandSample(TabletopHandSample.Create(t,Vector3.zero,Vector3.zero,Vector3.right*(mm/1000),Vector3.down,Vector4.one,Vector3.right,mm/1000),fresh);
 }
 public static string Check(){
 var result="";
 for(int mode=0;mode<3;mode++){
 var a=new Probe();a.FitConfirmationPending=mode==1;a.PlaneConfirmationPending=mode==0;
 a.Feed(80);a.Feed(20);a.Feed(45);a.Feed(20);int jitter=a.hits;
 a.Feed(20,false);a.Feed(20);int lost=a.hits;
 a.Feed(60);a.Feed(35);int armed=a.hits;
 a.Feed(80);a.Feed(20,true,true);a.Feed(20);int ui=a.hits;
 a.Feed(80);a.Feed(20);
 result+=mode+"="+jitter+","+lost+","+armed+","+ui+","+a.hits+" ";
 }
  int bad=0, cases=0;
 for(int mm=0;mm<=80;mm++)for(int repeats=1;repeats<=5;repeats++){
 var p=new Probe();p.Feed(80);p.Feed(35);
 for(int k=0;k<repeats;k++)p.Feed(mm);
 p.Feed(35);cases++;
 if(p.hits!=(mm>=60?2:1))bad++;
 }
 return result+"boundary="+bad+"/"+cases;
 }
}}
"@
Add-Type -ReferencedAssemblies (@($lib)+@(Get-ChildItem "$PSHOME/ref/*.dll" | Select-Object -ExpandProperty FullName)) -TypeDefinition $code -CompilerOptions '/nowarn:0414,0649'
$r=[MagicMR.Probe]::Check().Trim()
$r
if(!$Baseline -and $r -ne '0=1,1,2,2,3 1=1,1,2,2,3 2=1,1,2,2,3 boundary=0/405'){throw 'Unexpected duplicate or missing edge'}
