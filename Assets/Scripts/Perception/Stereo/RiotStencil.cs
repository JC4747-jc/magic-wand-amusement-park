using Unity.XR.PXR;
using UnityEngine;

namespace Perception
{
    // Optical coordinates: (0,0) is the top left. RGBA storage on the headset
    // and Texture2D pixel storage in the editor are both bottom-up.
    public sealed class RiotStencil
    {
        const int W=640, H=480;
        public const int Columns=112, Rows=140;

        public readonly struct Sheet
        {
            public readonly Vector2 centre, across, down;
            public Sheet(Vector2 centre, Vector2 across, Vector2 down)
            {
                this.centre=centre; this.across=across; this.down=down;
            }
            public Vector2 Pixel(float u,float v) => centre+across*(u-.5f)+down*(.5f-v);
        }

        readonly float[] mid=new float[H], span=new float[H];
        readonly Color32[] stencil=new Color32[Columns*Rows];
        public Texture2D Map { get; private set; }

        internal static bool Blue(byte[] data,int p)
        {
            int r=data[p], g=data[p+1], b=data[p+2];
            return b>40 && b-r>19 && b-g>13 && b*10>g*13 && b*10>r*14;
        }

        // Fit x as a function of y inside the registered lighter's neighbourhood.
        // Contiguous blue runs reject the hand. A second fit ignores narrow rows
        // clipped by the gripping thumb, keeping the print on the lighter axis.
        public bool Fit(byte[] rgba,int stride,Vector2 expected,float h,out Sheet sheet)
        {
            sheet=default;
            if(rgba==null || stride<W*4 || rgba.Length<stride*H || !float.IsFinite(expected.sqrMagnitude)
                || !(h>=29 && h<=275)) return false;
            if(FitRuns(rgba,stride,expected,h,3,out sheet)) return true;
            // The front label can interrupt the blue run by up to a third of
            // the casing width. Only retry when a solid blue fit is missing.
            return FitRuns(rgba,stride,expected,h,Mathf.RoundToInt(.11f*h)+1,out sheet);
        }

        bool FitRuns(byte[] rgba,int stride,Vector2 expected,float h,int gap,out Sheet sheet)
        {
            sheet=default;
            int left=Mathf.Max(0,Mathf.FloorToInt(expected.x-.52f*h));
            int right=Mathf.Min(W-1,Mathf.CeilToInt(expected.x+.52f*h));
            int first=Mathf.Max(0,Mathf.FloorToInt(expected.y-.55f*h));
            int last=Mathf.Min(H-1,Mathf.CeilToInt(expected.y+.53f*h));
            float best=0;
            for(int y=first;y<=last;y++)
            {
                span[y]=0;
                int start=-1, end=-1, row=(H-1-y)*stride, hits=0;
                float rank=0;
                for(int x=left;x<=right+gap;x++)
                {
                    if(x<=right && Blue(rgba,row+x*4))
                    {
                        if(start<0) { start=x; hits=0; }
                        hits++;
                        end=x;
                    }
                    else if(start>=0 && x-end>=gap)
                    {
                        float width=end-start+1, cx=(start+end+1)*.5f;
                        float distance=Mathf.Abs(cx-expected.x);
                        float score=width-.45f*distance;
                        if(width>.095f*h && width<.45f*h && distance<.36f*h && score>rank &&
                            (gap==3 || hits>=.57f*width))
                        {
                            span[y]=width; mid[y]=cx; rank=score;
                        }
                        start=-1;
                    }
                }
                if(span[y]<.39f*h) best=Mathf.Max(best,span[y]);
            }
            if(best<.14f*h) return false;
            float slope=0, x0=expected.x, widthFit=best, top=0;
            for(int pass=0;pass<2;pass++)
            {
                int n=0;
                float sx=0, sy=0, syy=0, sxy=0, sw=0, tail=0;
                top=H;
                for(int y=first;y<=last;y++)
                {
                    float dy=y+.5f-expected.y;
                    if(span[y]<widthFit*.63f || span[y]>widthFit*1.45f ||
                       (pass>0 && Mathf.Abs(mid[y]-x0-slope*dy)>widthFit*.29f)) continue;
                    n++;
                    sx+=mid[y]; sy+=dy; syy+=dy*dy; sxy+=dy*mid[y]; sw+=span[y];
                    top=Mathf.Min(top,y); tail=y;
                }
                float den=n*syy-sy*sy;
                if(n<h*.23f || tail-top<h*.26f || den<=1) return false;
                slope=(n*sxy-sy*sx)/den;
                x0=(sx-slope*sy)/n;
                widthFit=sw/n;
            }
            if(Mathf.Abs(slope)>.67f || widthFit<.14f*h || widthFit>.395f*h) return false;
            var axis=new Vector2(slope,1).normalized;
            var cross=new Vector2(axis.y,-axis.x);
            // Blue plastic starts below a dark metal cap. Do not infer a new
            // height from the often hidden bottom edge.
            float cy=Mathf.Clamp(top+.335f*h*axis.y,expected.y-.155f*h,expected.y+.155f*h);
            var centre=new Vector2(x0+slope*(cy-expected.y),cy);
            sheet=new Sheet(centre,cross*(widthFit*axis.y*4),axis*(h/.70f));
            return true;
        }

        // R: visible plastic or cap, G: protected foreground, B: camera lightness.
        // Only this small patch goes to the GPU. No full camera texture is retained.
        public void Sample(byte[] rgba,int stride,Sheet s)
        {
            if(!Map) Map=new Texture2D(Columns,Rows,TextureFormat.RGBA32,false,true) {
                wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear,name="Riot visibility"
            };
            for(int j=0;j<Rows;j++)
            {
                float v=(j+.5f)/Rows;
                int previousBlue=-1;
                Vector2 pt=s.Pixel(.5f/Columns,v),step=s.across/Columns;
                for(int i=0;i<Columns;i++,pt+=step)
                {
                    int index=j*Columns+i, x=Mathf.FloorToInt(pt.x),y=Mathf.FloorToInt(pt.y);
                    if(x<0 || y<0 || x>=W || y>=H) { stencil[index]=new Color32(0,255,0,255); continue; }
                    int k=(H-1-y)*stride+4*x;
                    int r=rgba[k],g=rgba[k+1],b=rgba[k+2];
                    bool blue=Blue(rgba,k);
                    bool warm=r>b+8 && r>g+4 && r>42;
                    bool cap=v>.718f && v<.864f && r+g+b<355;
                    bool inside=Mathf.Abs((i+.5f)/Columns-.5f)<.16f;
                    // Below the tape, an empty key must also cut away the
                    // offset paper fringe, or it floats across a hidden base.
                    bool hide=warm || (v<.32f && inside && !blue);
                    stencil[index]=new Color32((byte)(blue||cap ? 255:0),(byte)(hide ? 255:0),
                        (byte)((r*77+g*150+b*29)>>8),255);
                    if(!blue || v<.38f || v>.70f || Mathf.Abs(i-Columns/2)>Columns/8) continue;
                    // Close only interior gaps bounded on both sides by blue.
                    // Bright fingers, the outer edges and the grip stay protected.
                    if(previousBlue>=0 && i-previousBlue<=Columns/10)
                        for(int n=j*Columns+previousBlue+1;n<index;n++)
                            if(stencil[n].b<146) { stencil[n].r=255; stencil[n].g=0; }
                    previousBlue=i;
                }
            }
            Map.SetPixels32(stencil);
            Map.Apply(false,false);
        }
        public struct View
        {
            public RiotStencil.Sheet crop;
            public Vector3 centre, across, down;
        }

        public static bool Locate(StereoYoloLocator stereo,StereoPairBuffer.Eye eye,XrCameraIntrinsics lens,XrCameraExtrinsics extrinsics,
            Pose head,RiotStencil mask,out View view)
        {
            view=default;
            var p=extrinsics.pose.Position;
            var q=extrinsics.pose.Orientation;
            var camera=new Pose(new Vector3(p.X,p.Y,p.Z),new Quaternion(q.X,q.Y,q.Z,q.W).normalized);
            var k=new Vector4(lens.focalLength.X,lens.focalLength.Y,lens.principalPoint.X,lens.principalPoint.Y);
            Vector3 Project(Vector3 pt) => StereoFusionGeometry.HeadToOptical(
                Quaternion.Inverse(head.rotation)*(pt-head.position),camera);
            Vector2 Pixel(Vector3 a) => new Vector2(k.z+k.x*a.x/a.z,k.w+k.y*a.y/a.z);
            Vector3 bottom=Project(stereo.CurrentBottom);
            Vector3 top=Project(stereo.CurrentBottom+Vector3.up*stereo.RegisteredHeight);
            if(bottom.z<.12f || top.z<.12f) return false;
            float depth=(bottom.z+top.z)*.5f;
            Vector2 a=Pixel(bottom),b=Pixel(top);
            if(!mask.Fit(eye.pixels,eye.stride,(a+b)*.5f,Vector2.Distance(a,b),out var s)) return false;
            Vector3 World(Vector2 xy) => LighterDetectionOverlay.Project(xy,depth,k,camera,head);
            view.crop=s;
            view.centre=World(s.centre);
            view.across=World(s.centre+s.across)-view.centre;
            view.down=World(s.centre+s.down)-view.centre;
            return true;
        }

        public void Dispose()
        {
            if(!Map) return;
            if(Application.isPlaying) Object.Destroy(Map); else Object.DestroyImmediate(Map);
        }
    }
}
