$ErrorActionPreference='Stop'
$receiver='Assets/Scripts/Perception/ParkStereoReceiver.cs'
$matcher='Assets/Scripts/Perception/Stereo/StereoPatchMatcher.cs'
if((Get-FileHash $receiver).Hash -ne '1ab8f1b6355930740153a7a27a7f4bc6048276d8c019fa836d54cc852c17afc2'){throw 'receiver drift'}
if((Get-FileHash $matcher).Hash -ne '520c67bb4b1d4a3e5816dea59ae0df35039b72c8d7c7787c15ef868dac53033f'){throw 'matcher drift'}
$text=Get-Content $receiver -Raw
$start=$text.IndexOf('if(controller.scenario==ParkScenario.Bugs && estimate.valid')
$retry=$text.Substring($start,$text.IndexOf('string failure=DepthFailure(estimate);',$start)-$start)
$start=$text.IndexOf('string DepthFailure(')
$gate=$text.Substring($start,$text.IndexOf('static bool Finite',$start)-$start)
$cs=Get-Content $matcher -Raw
$cs+=@"

public sealed class StereoGuard {
    enum ParkScenario { Bugs, Tree }
    static class Mathf {
        public static float Abs(float a)=>Math.Abs(a);
        public static int FloorToInt(float a)=>(int)Math.Floor(a);
        public static float Min(float a,float b)=>Math.Min(a,b);
        public static int Min(int a,int b)=>Math.Min(a,b);
    }
    float minDepth=.2f,maxDepth=3f;
    $gate
    public string Test(int central,int outer,int extent,bool bug,bool expect) {
        byte[] left=new byte[640*480],right=new byte[left.Length];
        int u=320,v=240,sx=24,sy=16;
        var intrinsics=new {x=500f};
        float baseline=.064f;
        var controller=new {scenario=bug?ParkScenario.Bugs:ParkScenario.Tree};
        var d=new {x1=u-extent,y1=v-extent,x2=u+extent,y2=v+extent};
        var rand=new Random(192);
        // Four off-centre inner tiles. The larger grid has eight separate outer tiles.
        for(int pass=0;pass<2;pass++) {
            int count=0;
            for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
                if(i==0 && j==0)continue;
                if(pass==0 && count++>=central)continue;
                int x=u+i*24*(pass+1),y=v+j*16*(pass+1);
                int shift=pass==0?40:outer;
                for(int dy=-4;dy<=4;dy++)for(int dx=-5;dx<=5;dx++){
                    int pos=(y+dy)*640+x+dx;
                    left[pos]=(byte)rand.Next(32,256);
                    if(shift>0)right[pos-shift]=left[pos];
                }
            }
        }
        var estimate=StereoPatchMatcher.EstimateDepth(left,right,640,480,u,v,500,baseline);
        int prior=estimate.acceptedSamples;
        var refWide=StereoPatchMatcher.EstimateDepth(left,right,640,480,u,v,500,baseline,48,32,checkLeftRight:true);
        if(prior!=central || (outer>0 && (refWide.acceptedSamples<5 || Math.Abs(refWide.disparityPixels-outer)>1)))throw new Exception("bad test geometry "+prior+" "+refWide.acceptedSamples+" "+refWide.disparityPixels);
        $retry
        bool accepted=DepthFailure(estimate)==null;
        if(accepted!=expect)throw new Exception("unexpected depth decision");
        return "inner="+prior+" outerShift="+outer+" boxHalf="+extent+" bugs="+bug+" accepted="+accepted;
    }
}
"@
Add-Type -TypeDefinition $cs
$test=[StereoGuard]::new()
$test.Test(4,40,170,$true,$true)
$test.Test(4,54,170,$true,$false)
$test.Test(4,28,170,$true,$false)
$test.Test(4,0,170,$true,$false)
$test.Test(3,40,170,$true,$false)
$test.Test(4,40,50,$true,$false)
$test.Test(4,40,170,$false,$false)
$test.Test(5,54,170,$true,$true)

