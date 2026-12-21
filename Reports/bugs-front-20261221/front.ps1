$ErrorActionPreference='Stop'
$p='Assets/Scripts/MagicMR/ParkController.cs'
if((Get-FileHash $p).Hash -ne 'd433a7d368b1cdd7c9ab15831fc46119e9a0c350c6440051b0beca186ee80ff4'){throw 'controller drift'}
$t=Get-Content $p -Raw
$i=$t.IndexOf('ParkActor candidate=null;', $t.IndexOf('ParkActor Point('))
$pick=$t.Substring($i,$t.IndexOf('if(candidate && select)', $i)-$i)
Add-Type -TypeDefinition @"
using System;
using System.Collections.Generic;
using Mathf=System.Math;
struct Vector3 {
    public float x,z;
    public static Vector3 operator -(Vector3 a,Vector3 b)=>new Vector3{x=a.x-b.x,z=a.z-b.z};
    public static Vector3 operator *(Vector3 a,float b)=>new Vector3{x=a.x*b,z=a.z*b};
    public static float Dot(Vector3 a,Vector3 b)=>a.x*b.x+a.z*b.z;
    public float magnitude=>(float)Math.Sqrt(x*x+z*z);
}
enum ParkScenario {Bugs,Pet}
class ParkActor {
    public Vector3 position;
    public ParkActor transform=>this;
    public bool tracked=true;
    public static implicit operator bool(ParkActor p)=>p!=null;
    public ParkActor(float x,float z){position=new Vector3{x=x,z=z};}
}
public class RayGuard {
    static ParkActor Pick(ParkScenario scenario,params ParkActor[] list){
        var actors=new Dictionary<int,ParkActor>();
        foreach(var item in list)actors.Add(actors.Count,item);
        var origin=new Vector3();
        var direction=new Vector3{z=1};
        $pick
        return candidate;
    }
    public static int Run(){
        var near=new ParkActor(.1f,1);
        var mid=new ParkActor(.04f,1.02f);
        var back=new ParkActor(0,1.04f);
        var far=new ParkActor(0,2);
        var equal=new ParkActor(0,1);
        var lost=new ParkActor(0,.5f){tracked=false};
        var bugs=ParkScenario.Bugs;
        int tests=0;
        void Check(ParkActor want,ParkActor got){if(want!=got)throw new Exception("case "+tests);tests++;}
        Check(near,Pick(bugs,far,near));
        Check(near,Pick(bugs,near,far));
        Check(equal,Pick(bugs,near,equal,lost));
        Check(equal,Pick(bugs,equal,near));
        Check(near,Pick(ParkScenario.Pet,mid,near));
        Check(null,Pick(bugs,new ParkActor(.18f,1),new ParkActor(0,3),new ParkActor(0,-1),lost));
        var set=new[]{near,mid,back};
        foreach(var a in set)foreach(var b in set)foreach(var c in set)
            if(a!=b && a!=c && b!=c)Check(mid,Pick(bugs,a,b,c));
        return tests;
    }
}
"@
[RayGuard]::Run()

