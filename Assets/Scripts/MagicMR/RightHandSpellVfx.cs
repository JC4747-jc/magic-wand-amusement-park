using UnityEngine;
using static MagicMR.SpellMesh;

namespace MagicMR
{
    public enum SpellKind
    {
        None, Summon, Burn, Life, Bloom, Scale, Interior, Freeze, Shatter, Pixels, Recall, Dismiss, Collage
    }

    // XR samples drive previews only. Accepted casts are short, independent snapshots.
    [DefaultExecutionOrder(990)]
    public sealed class RightHandSpellVfx : MonoBehaviour
    {
        static readonly Color Gold = new(1,.64f,.16f);
        static readonly Color Fire = new(1,.105f,.013f);
        static readonly Color Green = new(.018f,.97f,.39f);
        static readonly Color Pink = new(1,.105f,.38f);
        static readonly Color Violet = new(.59f,.15f,1);
        static readonly Color Frost = new(.056f,.68f,1);
        static readonly Color Silver = new(.49f,.87f,1);
        static readonly Color Blue = new(.105f,.24f,1);

        struct Fingers
        {
            public Vector3 thumb, index, middle, ring, little;
            public Vector3 this[int n] => n switch
            {
                0 => thumb, 1 => index, 2 => middle, 3 => ring, _ => little
            };
        }
        struct CastFrame
        {
            public SpellKind spell, previous;
            public Vector3 source, target, direction, other;
            public TabletopInteractionBase table;
            public bool paired;
            public Fingers fingers;
            public float start;
        }

        enum Cue { Off, Idle, ThumbUp, ThumbDown, Pinch, Point, Fist, Press, Blade, Frozen, Guide, PixelReady, Victory }
        readonly CastFrame[] casts = new CastFrame[3];
        readonly Vector3[] path = new Vector3[40];
        readonly float[] pathTime = new float[40];
        SpellMesh pen;
        Fingers fingers;
        Cue cue;
        Vector3 palm, tap, left, right, focus, cloud;
        int next, count, slot;
        bool hasTap;
        float previewAt = -100, trackedAt = -100, spreadAt = -100, tapAt = -100;
        float charge, spread, morph, tapSince;

        public static RightHandSpellVfx GetOrCreate(GameObject owner)
        {
            return owner.TryGetComponent<RightHandSpellVfx>(out var fx) ? fx : owner.AddComponent<RightHandSpellVfx>();
        }

        public static SpellKind Kind(EditDimension d) => d switch
        {
            EditDimension.Appearance => SpellKind.Burn,
            EditDimension.Agency => SpellKind.Life,
            EditDimension.Deconstruction => SpellKind.Bloom,
            EditDimension.Scale => SpellKind.Scale,
            _ => SpellKind.None
        };

        static Color Hue(SpellKind k) => k switch
        {
            SpellKind.Burn => Fire, SpellKind.Life => Green, SpellKind.Bloom => Pink,
            SpellKind.Scale or SpellKind.Interior => Violet, SpellKind.Freeze => Frost,
            SpellKind.Collage => Pink, SpellKind.Shatter => Silver, SpellKind.Pixels or SpellKind.Recall => Blue, _ => Gold
        };

        // The manager and the animation use this same unscaled clock.
        public static float Travel(SpellKind k) => k switch
        {
            SpellKind.Shatter or SpellKind.Scale or SpellKind.Interior => .12f,
            SpellKind.Burn => .15f, SpellKind.Life => .18f, SpellKind.Freeze => .20f,
            SpellKind.Summon or SpellKind.Pixels => .22f, SpellKind.Bloom => .24f,
            SpellKind.Recall => .68f, SpellKind.Dismiss => .48f, _ => .18f
        };

        void Awake()
        {
            if (pen != null) return;
            var shader = Resources.Load<Shader>("MagicMR/HandSpell");
            if (!shader) { enabled = false; Debug.LogError("HandSpell shader missing",this); return; }
            pen = new SpellMesh(transform,shader);
        }

        public void Track(TabletopGestureRules.Sample s, Vector3 thumb)
        {
            trackedAt = s.time;
            palm = s.palm;
            fingers.index = s.index;
            fingers.thumb = thumb;
            SetTips(s.index,s.index,s.index);
        }

        public void SetTips(Vector3 middle, Vector3 ring, Vector3 little)
        {
            fingers.middle=middle; fingers.ring=ring; fingers.little=little;
        }

        public void Spread(Vector3 a, Vector3 b, float amount, float now)
        {
            spreadAt = now;
            left = a; right = b; spread = Mathf.Clamp01(amount);
        }

        void Show(Cue mode, float progress, float now)
        {
            if (mode != cue || now-previewAt > .15f) count=0;
            cue=mode; charge=Mathf.Clamp01(progress); previewAt=now;
        }

        public void Preview(TabletopGestureRules.Sample s, TabletopGestureRules rules, Vector3 target)
        {
            focus=target;
            if (s.fist)
            {
                morph=s.allowPixels ? Mathf.InverseLerp(.40f,TabletopGestureRules.PixelHold,rules.FistSeconds) : 0;
                Show(Cue.Fist,Mathf.InverseLerp(.12f,.30f,rules.FistSeconds),s.time);
            }
            else if (rules.ChargingPinch) Show(Cue.Pinch,1-s.pinch/.06f,s.time);
            else if (rules.Pointing)
            {
                if (rules.FirstTap)
                {
                    if (!hasTap || tap!=rules.FirstTapPosition) tapSince=s.time;
                    tapAt=s.time; tap=rules.FirstTapPosition;
                }
                hasTap=rules.FirstTap;
                Show(Cue.Point,hasTap?1:.5f,s.time);
            }
            else if (s.allowIce && s.palmDown) Show(Cue.Press,rules.FreezeCharge(palm),s.time);
            else Show(Cue.Idle,0,s.time);
            if (cue!=Cue.Point) hasTap=false;
            if (cue!=Cue.Idle && cue!=Cue.Point && cue!=Cue.Pinch) return;
            Vector3 p = Origin();
            if (count>0)
            {
                float delta = Vector3.Distance(path[(next+path.Length-1)%path.Length],p);
                if (delta<.0015f) return;
                if (delta>.10f) count=0;
            }
            path[next]=p; pathTime[next]=s.time;
            count=Mathf.Min(count+1,path.Length);
            next=(next+1)%path.Length;
        }

        public void SummonPreview(Vector3 tip, float progress, float now)
        {
            fingers.thumb=tip;
            Show(progress>0 ? Cue.ThumbUp : Cue.Off,progress,now);
        }

        public void CollagePreview(Vector3 index, Vector3 middle, float progress, float now)
        {
            fingers.index=index;
            fingers.middle=middle;
            Show(Cue.Victory,progress,now);
        }

        public void DismissPreview(Vector3 tip, float progress, float now)
        {
            fingers.thumb=tip;
            Show(Cue.ThumbDown,progress,now);
        }

        public void IceReady(bool open) => Show(open ? Cue.Blade : Cue.Frozen,1,trackedAt);
        public void PixelReady() => Show(Cue.PixelReady,1,trackedAt);
        public void Guide(Vector3 center, Vector3 target, float elapsed)
        {
            cloud=center; focus=target;
            Show(Cue.Guide,elapsed/.38f,trackedAt);
        }

        Vector3 Origin() => cue switch
        {
            Cue.ThumbUp or Cue.ThumbDown => fingers.thumb,
            Cue.Pinch => (fingers.index+fingers.thumb)*.5f,
            Cue.Idle or Cue.Point or Cue.Frozen => fingers.index,
            _ => palm
        };

        public Vector3 Source(SpellKind kind, Vector3 fallback)
        {
            if ((kind==SpellKind.Scale || kind==SpellKind.Interior) && Time.unscaledTime-spreadAt<.10f) return right;
            if (Time.unscaledTime-trackedAt>.15f) return fallback;
            return kind switch
            {
                SpellKind.Burn => (fingers.index+fingers.thumb)*.5f,
                SpellKind.Life => fingers.index, _ => palm
            };
        }

        public void Cast(EditDimension d, Vector3 target, Vector3 fallback, bool hasFallback)
        {
            if (!hasFallback && Time.unscaledTime-trackedAt>.15f) return;
            Release(Kind(d),Source(Kind(d),fallback),target,Time.unscaledTime);
        }

        public void Summon(Vector3 tip, Vector3 target) =>
            Release(SpellKind.Summon,tip,target,Time.unscaledTime);

        public void Reclaim(SpellKind previous, Vector3 target, Vector3 thumb) =>
            Release(SpellKind.Dismiss,target,thumb,Time.unscaledTime,previous:previous);

        public void FollowReclaim(Vector3 thumb)
        {
            ref var last=ref casts[(slot+casts.Length-1)%casts.Length];
            if (last.spell==SpellKind.Dismiss) last.target=thumb;
        }

        public void Release(SpellKind kind, Vector3 source, Vector3 target, float now,
            Vector3 direction=default, TabletopInteractionBase table=null, SpellKind previous=SpellKind.None)
        {
            if (kind==SpellKind.None || pen==null || !isActiveAndEnabled) return;
            bool life=kind==SpellKind.Life;
            casts[slot] = new CastFrame {
                spell=kind, previous=previous, source=source, target=target, start=now,
                paired=life ? hasTap && now-tapAt<.15f : now-spreadAt<.10f,
                other=life ? tap : left, direction=direction, table=table, fingers=fingers
            };
            slot=(slot+1)%casts.Length;
            StopPreview();
        }

        public void StopPreview()
        {
            cue=Cue.Off; count=0; hasTap=false;
            trackedAt=previewAt=spreadAt=tapAt=-100;
        }

        public void Clear()
        {
            StopPreview();
            System.Array.Clear(casts,0,casts.Length);
            slot=0;
            pen?.Hide();
        }

        void OnDisable() => Clear();
        void OnApplicationPause(bool paused) { if (paused) Clear(); }
        void OnDestroy() { pen?.Dispose(); pen=null; }

        void LateUpdate() => Draw(Time.unscaledTime,Camera.main);

        // Explicit time also lets the editor replay the actual runtime renderer.
        public void Draw(float now, Camera camera)
        {
            if (pen==null || !isActiveAndEnabled) return;
            pen.Begin(camera ? camera.transform : null);
            if (now-previewAt<=.15f && cue!=Cue.Off) DrawPreview(now);
            for (int i=0;i<casts.Length;i++)
            {
                ref var cast=ref casts[i];
                if (cast.spell==SpellKind.None) continue;
                float age=now-cast.start;
                if (age>Travel(cast.spell)+.63f) { cast=default; continue; }
                if (cast.table) cast.target=cast.table.VisualPosition;
                if (age>=0) DrawSpell(cast,age);
            }
            pen.Upload();
        }

        // Float the sigil just above the skin, on the eye-facing side of the palm.
        Vector3 PalmSurface(Vector3 p) => p-pen.forward*.036f;
        Vector3 SnowCenter(Vector3 p) => PalmSurface(p)-Vector3.up*.050f;

        void DrawPreview(float now)
        {
            var p=Origin();
            float pulse=1+.13f*Mathf.Sin(now*5);
            if (now-spreadAt<.08f && (cue==Cue.Idle || cue==Cue.Press))
            {
                Thread(PalmSurface(left),focus,Violet,now,spread,.86f);
                Thread(PalmSurface(right),focus,Violet,now,spread,.86f);
                return;
            }
            if (cue==Cue.Victory)
            {
                var center=(fingers.index+fingers.middle)*.5f-pen.forward*.008f;
                pen.Star(fingers.index,.008f*pulse,Pink,now*4);
                pen.Star(fingers.middle,.008f*pulse,Silver,-now*4);
                pen.Ring(center,.018f,Tint(Gold,.84f),.002f,now*.75f,4,1,charge);
                return;
            }
            if (cue==Cue.ThumbUp || cue==Cue.ThumbDown)
            {
                float turn=now*(cue==Cue.ThumbUp?9:-9);
                pen.Star(p,.005f+.009f*charge,Gold,turn*.14f);
                pen.Ring(p,.016f,Tint(Gold,.74f),.002f,turn,28,1,charge);
                for (int i=0;i<4;i++)
                    pen.Star(p+pen.Radial(turn+i*Tau/4)*(.023f-.019f*charge),.0032f,Gold,turn);
                return;
            }
            if (cue==Cue.Fist)
            {
                p=PalmSurface(p);
                Color c=Color.Lerp(Color.Lerp(Gold,Pink,charge),Blue,morph);
                pen.Star(p,.006f+.009f*charge,c,now);
                for (int i=0;i<8;i++)
                {
                    float a=now*3+i*Tau/8;
                    float t=Mathf.Repeat(now*1.9f+i*.37f,1);
                    pen.Star(p+pen.Radial(a)*(.046f-.034f*t),.003f,Tint(c,Mathf.Sin(t*Mathf.PI)),a);
                    Vector3 petal=p+pen.Radial(a)*.015f;
                    if (morph<1 && charge>0) pen.Petal(petal,.015f*charge,a,.4f,Tint(Pink,charge*(1-morph)));
                    if (morph>0) pen.Cube(p+pen.Radial(a)*.024f,.005f,now,Tint(Blue,morph));
                }
                if (morph>0) pen.Cube(p,.039f,now*2,Tint(Blue,morph));
                return;
            }
            if (cue==Cue.Press || cue==Cue.Frozen || cue==Cue.Blade)
            {
                for (int i=0;i<5;i++) pen.Star(fingers[i],.004f+.002f*charge,Frost,now);
                if (cue==Cue.Press)
                {
                    var center=SnowCenter(p);
                    pen.Flake(center,.028f+.009f*charge,now*1.4f,Tint(Frost,.48f+.52f*charge));
                    pen.Ring(center,.037f,Tint(Silver,.66f),.0014f,now,36,1,charge);
                }
                if (cue==Cue.Blade)
                    for (int i=1;i<4;i++) pen.Line(fingers[i],fingers[i+1],.0026f,Silver);
                return;
            }
            if (cue==Cue.Guide || cue==Cue.PixelReady)
            {
                Vector3 hub=PalmSurface(p)+.027f*Vector3.up;
                pen.Cube(hub,.018f,now*2,Blue);
                pen.Star(hub,.006f,Gold,now);
                if (cue==Cue.Guide)
                    for (int i=0;i<3;i++)
                    {
                        float a=now*2+i*Tau/3;
                        var end=Vector3.Lerp(focus,cloud+pen.Radial(a)*.048f,charge);
                        Thread(hub,end,i==1?Violet:Blue,now+i,.35f,.62f);
                    }
                return;
            }
            Color color=cue==Cue.Pinch?Fire:cue==Cue.Point?Green:Gold;
            for (int i=1;i<count;i++)
            {
                int n=(next-i+path.Length)%path.Length;
                int prior=(n-1+path.Length)%path.Length;
                float fade=1-(now-pathTime[prior])/.26f;
                if (fade<=0) break;
                pen.Line(path[n],path[prior],.0028f*fade,Tint(color,fade*.82f));
                if (n%5==0) pen.Star(path[n]+pen.up*(1-fade)*.012f,.0018f,Tint(color,fade),now);
            }
            pen.Star(p,(.0048f+.006f*charge)*pulse,color,now*.68f);
            if (cue==Cue.Point && hasTap)
            {
                pen.Star(tap,.007f,Green,-now);
                float ripple=Mathf.Clamp01((now-tapSince)/.42f);
                pen.Ring(tap,.023f*ripple,Tint(Green,1-ripple));
                pen.Line(tap,p,.0016f,Tint(Green,.52f));
            }
            for (int i=0;i<(cue==Cue.Pinch?8:3);i++)
            {
                float t=Mathf.Repeat(now*(cue==Cue.Pinch?3:.85f)+i*.38f,1);
                var dust=p+pen.Radial(i*2.4f+now)*.007f+Vector3.up*t*(cue==Cue.Pinch?.024f:.009f);
                pen.Star(dust,.002f,Tint(color,Mathf.Sin(t*Mathf.PI)),now,true);
            }
        }

        void Thread(Vector3 start, Vector3 end, Color c, float time, float tension, float alpha)
        {
            Vector3 last=start;
            for (int i=1;i<=24;i++)
            {
                float t=i/24f;
                var bend=pen.Radial(t*Tau*1.5f-time*5)*(.012f-.010f*tension);
                var p=Vector3.Lerp(start,end,t)+bend*Mathf.Sin(t*Mathf.PI);
                pen.Line(last,p,.0031f,Tint(c,alpha));
                if (Mathf.Repeat(t*2+time*1.9f,1)<.085f) pen.Star(p,.003f,Tint(c,alpha),time);
                last=p;
            }
            pen.Star(start,.008f,Tint(c,alpha),time);
        }

        Vector3 Arc(Vector3 start, Vector3 end, SpellKind kind, float u, int lane)
        {
            Vector3 pos=Vector3.Lerp(start,end,u);
            Vector3 bend=kind switch
            {
                SpellKind.Shatter => pen.up*.006f,
                SpellKind.Freeze => pen.up*.012f,
                SpellKind.Bloom => pen.up*.03f+pen.Radial(u*Tau*1.35f)*(.019f*lane),
                SpellKind.Life => pen.Radial(u*Tau)*(.014f*lane)+pen.up*.022f,
                SpellKind.Dismiss => pen.Radial(u*Tau+lane*2.4f)*.027f,
                SpellKind.Pixels => pen.up*.019f+pen.right*(.006f*Mathf.Sin(u*Tau*2)),
                _ => pen.up*.034f
            };
            return pos+Mathf.Sin(u*Mathf.PI)*bend;
        }

        void Comet(SpellKind k, Vector3 start, Vector3 end, float progress, Color c, int lane)
        {
            float head=Mathf.Min(progress,1), tail=Mathf.Max(0,progress-.67f);
            if (tail>=head) return;
            Vector3 last=Arc(start,end,k,tail,lane);
            float fade=Mathf.Clamp01((1.67f-progress)*1.5f);
            for (int i=1;i<=24;i++)
            {
                float u=i/24f;
                var p=Arc(start,end,k,Mathf.Lerp(tail,head,u),lane);
                pen.Line(last,p,(.0006f+.0052f*u)*fade,Tint(c,u*fade));
                if (i%3==0)
                {
                    var dust=p+pen.Radial(i*3.7f+progress*4)*(.002f+.012f*(1-u));
                    if (k==SpellKind.Bloom) pen.Petal(dust,.012f,i+progress*5,i+progress*3,Tint(c,fade));
                    else if (k==SpellKind.Pixels) pen.Cube(dust,.003f+u*.004f,i*.7f,Tint(c,fade));
                    else pen.Star(dust,.003f,Tint(c,fade),i*.5f);
                }
                last=p;
            }
            if (progress<=1)
            {
                pen.Star(last,k==SpellKind.Burn?.016f:.011f,c,progress*3);
                if (k==SpellKind.Burn) pen.Star(last,.009f,Gold,0,true);
            }
        }

        void DrawSpell(CastFrame s, float age)
        {
            var k=s.spell;
            float duration=Travel(k), progress=age/duration;
            float t=Mathf.Clamp01(progress);
            float hit=age-duration, fade=1-Mathf.Clamp01(hit/.60f);
            Color c=Hue(k);
            Vector3 a=s.source, b=s.target;
            if (k==SpellKind.Freeze) a=SnowCenter(a);
            else if (k==SpellKind.Bloom || k==SpellKind.Pixels || k==SpellKind.Recall ||
                k==SpellKind.Scale || k==SpellKind.Interior || k==SpellKind.Shatter) a=PalmSurface(a);
            var head=Arc(a,b,k,t,1);
            if (age<.20f)
            {
                float flash=1-age/.20f;
                pen.Star(a,.033f*flash,Tint(c,flash),age*4);
                pen.Star(a,.014f*flash,Tint(Gold,flash),age*4+.75f);
            }
            if (k==SpellKind.Dismiss)
            {
                if (progress>=1)
                {
                    float after=Mathf.Clamp01(1-(age-duration)/.12f);
                    pen.Star(b,.015f*after,Tint(Gold,after),age*5);
                    return;
                }
                for (int i=0;i<22;i++)
                {
                    float u=Mathf.Clamp01(progress*1.38f-i*.017f);
                    var start=a+pen.Radial(i*2.4f)*(.01f+i*.0013f);
                    var p=Arc(start,b,k,u,i);
                    var tint=Tint(Color.Lerp(Hue(s.previous),Gold,u),1-u*u);
                    if (s.previous==SpellKind.Pixels && u<.55f) pen.Cube(p,.005f,i+u,tint);
                    else if (s.previous==SpellKind.Bloom && u<.55f) pen.Petal(p,.012f,i+u,u,tint);
                    else if (s.previous==SpellKind.Freeze && u<.55f && i%4==0) pen.Flake(p,.007f,i+u,tint);
                    else pen.Star(p,.0048f,tint,u+i);
                }
                pen.Star(b,.014f,Tint(Gold,Mathf.Sin(t*Mathf.PI*.55f)),age*4);
                return;
            }
            if (k==SpellKind.Scale || k==SpellKind.Interior)
            {
                float alpha=Mathf.Clamp01(1-hit/.36f);
                if (alpha>0)
                {
                    Thread(a,b,Violet,age*2,t,alpha);
                    if (s.paired) Thread(PalmSurface(s.other),b,Violet,age*2,t,alpha);
                }
            }
            else if (k==SpellKind.Shatter)
            {
                Vector3 dir=s.direction;
                if (dir.sqrMagnitude<.1f) dir=pen.right;
                float cut=Mathf.Clamp01((age-duration)/.14f);
                var center=head+dir*cut*.12f;
                for (int i=-18;i<18 && cut<1;i++)
                {
                    Vector3 Blade(float u) => center+pen.up*(u*.052f)-dir*(u*u*.035f);
                    float u=i/18f;
                    pen.Line(Blade(u),Blade(u+1/18f),.008f*(1-u*u),Tint(Silver,1-cut));
                    if (i%4==0) pen.Star(Blade(u)-dir*.016f,.003f,Tint(Frost,1-cut),i);
                }
            }
            else if (k==SpellKind.Freeze)
            {
                if (progress<1.20f)
                {
                    pen.Flake(head,.036f-.012f*t,age*4,Tint(Frost,Mathf.Clamp01(6-progress*5)));
                    for (int i=0;i<5;i++)
                        pen.Line(s.fingers[i],head,.0023f,Tint(Silver,.78f*(1-t*t)),.28f);
                }
            }
            else
            {
                Comet(k,a,b,progress,c,1);
                if (k==SpellKind.Life || k==SpellKind.Bloom)
                    Comet(k,k==SpellKind.Life && s.paired?s.other:a,b,progress,k==SpellKind.Life?Green:Gold,-1);
                if (k==SpellKind.Bloom && age<.31f)
                {
                    for (int i=0;i<7;i++)
                    {
                        float angle=Tau*i/7+age*3;
                        pen.Petal(a+pen.Radial(angle)*.016f,.028f,angle,.38f,Tint(Pink,1-age/.31f));
                    }
                    pen.Star(a,.010f,Tint(Gold,1-age/.31f),age*8);
                }
                if (k==SpellKind.Recall && progress<1)
                    pen.Cube(a,.026f*(1-t),age*5,Tint(Blue,1-t));
            }
            if (hit<0 || fade<=0) return;
            // Keep contact highlights on the visible face of the opaque casing.
            var contact=b-pen.forward*.014f;
            float burst=1-Mathf.Clamp01(hit/.19f);
            pen.Star(contact,.032f*burst,Tint(c,burst),hit*6);
            pen.Star(contact,.015f*burst,Tint(Gold,burst),hit*6+.8f);
            float ease=1-fade*fade;
            switch (k)
            {
                case SpellKind.Collage:
                    for (int n=0;n<7;n++)
                    {
                        float angle=n*Tau/7+hit*3;
                        var chip=contact+pen.Radial(angle)*(.01f+ease*.045f);
                        pen.Ring(chip,.007f*fade,Tint(n%2==0 ? Pink : Silver,fade),.003f,angle,4,.68f);
                    }
                    break;
                case SpellKind.Summon:
                    var lift=b+Vector3.up*Mathf.Lerp(-.042f,.050f,ease);
                    pen.Ring(lift,.031f,Tint(Gold,fade),.0035f,0,40,.32f);
                    for (int i=0;i<9;i++)
                    {
                        float angle=i*Tau/9+hit*7;
                        pen.Star(lift+.031f*(pen.right*Mathf.Cos(angle)+pen.up*.32f*Mathf.Sin(angle)),
                            .0045f,Tint(Gold,fade),angle);
                    }
                    break;
                case SpellKind.Bloom:
                    for (int i=0;i<15;i++)
                    {
                        float angle=i*2.4f+hit*8;
                        var orbit=pen.right*Mathf.Cos(angle)+pen.forward*Mathf.Sin(angle);
                        var flower=b+orbit*(.022f+.024f*ease)+Vector3.up*(.05f*ease-.065f*hit*hit+.024f*Mathf.Sin(i*3.8f));
                        pen.Petal(flower,.013f,i+hit*5,i-hit*7,Tint(i%4==0?Gold:Pink,Mathf.Min(1,fade*2)));
                    }
                    break;
                case SpellKind.Life:
                    for (int i=0;i<2;i++)
                    {
                        float u=Mathf.Clamp01((hit-i*.14f)/.41f);
                        if (u>0) pen.Ring(contact,.057f*u,Tint(Green,1-u),.0036f);
                    }
                    Heart(contact+pen.up*.061f,fade);
                    break;
                case SpellKind.Interior:
                    for (int i=-1;i<=1;i++)
                        pen.Ring(contact+pen.up*(.075f*i*ease),.048f,Tint(Violet,fade),.003f,.785f,4,.64f);
                    for (int i=-1;i<=1;i+=2)
                        pen.Line(contact+pen.right*.034f*i-pen.up*.075f*ease,
                            contact+pen.right*.034f*i+pen.up*.075f*ease,.002f,Tint(Violet,fade));
                    break;
                case SpellKind.Scale:
                    for (int i=0;i<3;i++)
                        pen.Ring(b,.021f+ease*(.05f+i*.015f),Tint(Violet,fade),.003f,0,40,1-i*.21f);
                    break;
                case SpellKind.Pixels:
                case SpellKind.Recall:
                    pen.Cube(b,.035f+ease*.036f,hit*2,Tint(Blue,fade));
                    pen.Ring(contact,.043f*ease,Tint(Silver,fade),.002f,.785f,4);
                    break;
                case SpellKind.Freeze:
                    pen.Flake(contact,.022f+.024f*ease,hit,Tint(Frost,fade));
                    break;
                case SpellKind.Shatter:
                    pen.Line(contact-s.direction*ease*.08f,contact+s.direction*ease*.08f,.004f,Tint(Silver,burst));
                    break;
            }
            for (int i=0;i<17;i++)
            {
                float phase=i*2.4f;
                Vector3 p=contact+pen.Radial(phase)*(.01f+ease*(.022f+.014f*Mathf.Sin(i*4.2f)));
                if (k==SpellKind.Burn)
                {
                    var ember=p+Vector3.up*(hit*.16f-hit*hit*.23f);
                    pen.Line(p,ember,.0022f,Tint(i%3==0?Gold:Fire,fade),.12f);
                    p=ember;
                    pen.Star(a+pen.Radial(phase)*ease*.021f+Vector3.up*hit*.058f,.002f,Tint(Fire,fade),hit,true);
                }
                if (k==SpellKind.Shatter) p+=s.direction*hit*.13f-Vector3.up*.25f*hit*hit;
                pen.Star(p,.002f+.002f*Mathf.Abs(Mathf.Cos(phase)),Tint(i%4==0?Gold:c,fade),phase+hit*3,i%3!=0);
            }
        }

        void Heart(Vector3 center,float fade)
        {
            float radius=.00084f*(1+.18f*Mathf.Sin(fade*18));
            var last=Vector3.zero;
            for (int i=0;i<=36;i++)
            {
                float a=i*Tau/36, x=Mathf.Sin(a);
                float y=13*Mathf.Cos(a)-5*Mathf.Cos(2*a)-2*Mathf.Cos(3*a)-Mathf.Cos(4*a);
                var p=center+radius*(pen.right*16*x*x*x+pen.up*y);
                if (i>0) pen.Line(last,p,.0028f,Tint(Green,fade));
                last=p;
            }
        }
    }
}
