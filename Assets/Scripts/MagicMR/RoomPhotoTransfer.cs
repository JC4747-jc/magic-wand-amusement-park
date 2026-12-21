using System;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;

namespace MagicMR
{
    // Original effect using the existing room relief. The image is a rendered preview,
    // not a reconstructed photograph or a replacement for real target recognition.
    public sealed class RoomPhotoTransfer : MonoBehaviour
    {
        public const int Columns=32, Rows=48, ParticleBudget=Columns*Rows;
        public const float Duration=1.85f;
        public bool Running { get; private set; }
        public float Elapsed { get; private set; }
        public string Stage=>!Running?"idle":Elapsed<.2f?"photo":Elapsed<.85f?"gather":Elapsed<ReleaseAt?"held":"release";
        // Wait for the first strand to reach the wall before exposing lake pixels.
        public float Reveal=>Running?Mathf.SmoothStep(0,1,Mathf.InverseLerp(lakeArtwork?1.49f:1.18f,Duration,Elapsed)):1;
        public int LiveParticles=>particles?particles.particleCount:0;
        public Texture2D Photo=>photo;
        public Vector3 Focus=>focus;
        public Vector3 ParticleAnchor=>particleAnchor;
        const float ReleaseAt=1.02f;
        Transform window,card;
        Renderer landscape;
        ParticleSystem particles;
        ParticleSystem.Particle[] buffer;
        Vector3[] imagePoints,scenePoints;
        Color32[] colors;
        Texture2D photo, lakeArtwork;
        Material photoMaterial,particleMaterial;
        Vector3 focus,particleAnchor,cardOrigin;
        bool freshPalm;
        Quaternion cardRotation;
        float sceneScale;

        public void Initialize(Transform roomWindow,Renderer roomLandscape,Texture2D lake=null)
        { window=roomWindow;landscape=roomLandscape;lakeArtwork=lake; }

        internal void FollowPalm(Vector3 palm)
        {
            if(lakeArtwork && Running && Elapsed<ReleaseAt && TabletopHandSample.Finite(palm)){
                focus=palm+Vector3.up*.025f;
                freshPalm=true;
            }
        }

        void Prepare()
        {
            if(photo)return;
            var soft=Resources.Load<Shader>("MagicMR/SoftParticle");
            var unlit=Resources.Load<Shader>("MagicMR/PhotoCard");
            if(!soft||!unlit)throw new InvalidOperationException("Photo transfer shaders missing");
            if(lakeArtwork){
                photo=lakeArtwork;
                imagePoints=new Vector3[ParticleBudget];scenePoints=new Vector3[ParticleBudget];colors=new Color32[ParticleBudget];
                for(int y=0;y<Rows;y++)for(int x=0;x<Columns;x++){
                    int i=y*Columns+x;
                    float u=(x+.5f)/Columns,v=(y+.5f)/Rows;
                    imagePoints[i]=new Vector3((u-.5f)*.20f,(v-.5f)*.325f,0);
                    scenePoints[i]=RoomWindowLandscape.LakePoint(u,v);
                    colors[i]=photo.GetPixelBilinear(u,v);
                }
            }else LoadBakedPhoto();
            card=GameObject.CreatePrimitive(PrimitiveType.Quad).transform;card.name="Room photo card";card.SetParent(transform,false);
            var collider=card.GetComponent<Collider>();collider.enabled=false;Destroy(collider);
            photoMaterial=new Material(unlit){name="Owned room photo card"};photoMaterial.SetTexture("_BaseMap",photo);
            card.GetComponent<Renderer>().sharedMaterial=photoMaterial;card.gameObject.SetActive(false);
            var go=new GameObject("Room photo particles - bounded");go.transform.SetParent(transform,false);
            particles=go.AddComponent<ParticleSystem>();particles.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);
            var main=particles.main;main.playOnAwake=false;main.loop=false;main.maxParticles=ParticleBudget;
            main.simulationSpace=ParticleSystemSimulationSpace.World;main.startSpeed=0;
            var emission=particles.emission;emission.enabled=false;var shape=particles.shape;shape.enabled=false;
            var renderer=go.GetComponent<ParticleSystemRenderer>();particleMaterial=new Material(soft){name="Owned room photo particles"};
            renderer.sharedMaterial=particleMaterial;renderer.shadowCastingMode=ShadowCastingMode.Off;renderer.receiveShadows=false;
            buffer=new ParticleSystem.Particle[ParticleBudget];
        }

        void LoadBakedPhoto()
        {
            // Both resources come from the fixed original room relief. Loading
            // them avoids a blocking GPU readback and triangle scan in a hand frame.
            var preview=Resources.Load<TextAsset>("MagicMR/RoomPhotoPreview");
            var depths=Resources.Load<TextAsset>("MagicMR/RoomPhotoDepth");
            if(!preview||!depths)throw new InvalidOperationException("Baked room photo resources missing");
            var data=depths.bytes;
            if(data.Length!=2*sizeof(int)+ParticleBudget*sizeof(float))
                throw new InvalidOperationException("Room photo depth lattice has the wrong size");
            using var stream=new MemoryStream(data,false);
            using var reader=new BinaryReader(stream);
            if(reader.ReadInt32()!=Columns||reader.ReadInt32()!=Rows)
                throw new InvalidOperationException("Room photo depth lattice dimensions changed");
            var texture=new Texture2D(128,208,TextureFormat.RGB24,false){name="Owned room rendered photo preview"};
            if(!texture.LoadImage(preview.bytes)||texture.width!=128||texture.height!=208){
                Destroy(texture);
                throw new InvalidOperationException("Room photo preview could not be decoded");
            }
            photo=texture;
            imagePoints=new Vector3[ParticleBudget];
            scenePoints=new Vector3[ParticleBudget];
            colors=new Color32[ParticleBudget];
            for(int y=0;y<Rows;y++)for(int x=0;x<Columns;x++) {
                int i=y*Columns+x;float u=(x+.5f)/Columns,v=(y+.5f)/Rows;
                imagePoints[i]=new Vector3((u-.5f)*.20f,(v-.5f)*.325f,0);
                scenePoints[i]=new Vector3((u-.5f)*.32f,v*.516f,reader.ReadSingle());
                colors[i]=photo.GetPixelBilinear(u,v);
            }
        }
#if UNITY_EDITOR
        // Sample the same particle paths without advancing a live gesture or the game clock.
        public void SamplePreview(Vector3 hand, Camera view, float seconds)
        {
            if(!view || !float.IsFinite(seconds))return;
            BeginFrom(hand,view);
            Elapsed=Mathf.Clamp(seconds,0,Duration);
            if(Elapsed>=Duration){Cancel();return;}
            Draw();
        }
#endif
        public void Begin(Vector3 hand)=>BeginFrom(hand,Camera.main);
        void BeginFrom(Vector3 hand,Camera mainCamera)
        {
            if(!TabletopHandSample.Finite(hand)||!window||!landscape)return;
            Prepare();Cancel();particleAnchor=focus=hand;Elapsed=0;Running=true;
            sceneScale=lakeArtwork?1:Mathf.Clamp(window.parent.lossyScale.y,.1f,3);
            var right=mainCamera?mainCamera.transform.right:window.parent.right;
            cardOrigin=hand+(right*.12f+Vector3.up*.12f)*sceneScale;
            cardRotation=mainCamera?Quaternion.LookRotation(cardOrigin-mainCamera.transform.position,mainCamera.transform.up):window.rotation;
            card.SetPositionAndRotation(cardOrigin,cardRotation);card.localScale=Vector3.one;
            // Keep the preview proportional to the fitted room; the photograph
            // must not become a full-size panel through miniature furniture.
            card.localScale=new Vector3(.20f*sceneScale/Mathf.Max(.001f,Mathf.Abs(transform.lossyScale.x)),.325f*sceneScale/Mathf.Max(.001f,Mathf.Abs(transform.lossyScale.y)),1);
            card.gameObject.SetActive(true);Draw();
        }
        public void Step(float dt)
        {
            if(!Running||!float.IsFinite(dt)||dt<0)return;
            float step=Mathf.Min(dt,.1f);
            if(freshPalm && step>0){
                // Only smooth the visual attachment. Never extrapolate a lost
                // hand or carry corrections across the start of the flight.
                float follow=Mathf.Min(step,Mathf.Max(0,ReleaseAt-Elapsed));
                var error=focus-particleAnchor;
                float rate=Mathf.Lerp(15f,48f,Mathf.InverseLerp(.008f,.05f,error.magnitude));
                particleAnchor+=Vector3.ClampMagnitude(error*(1-Mathf.Exp(-rate*follow)),1.5f*follow);
                freshPalm=false;
            }
            Elapsed=Mathf.Min(Duration,Elapsed+step);Draw();
            if(Elapsed>=Duration){Running=false;card.gameObject.SetActive(false);particles.Clear();}
        }
        static float PeelDelay(int i)=>.004f*(i%Columns)+.002f*(i/Columns)+.09f*((i*37)%101)/100;
        void Draw()
        {
            card.gameObject.SetActive(Elapsed<(lakeArtwork?.51f:.2f));
            if(lakeArtwork && card.gameObject.activeSelf)photoMaterial.SetFloat("_Peel",Elapsed-.2f);
            if(Elapsed<.2f){particles.Clear();return;}
            float commonGather=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.2f,.85f,Elapsed));
            float release=Mathf.SmoothStep(0,1,Mathf.InverseLerp(ReleaseAt,Duration,Elapsed));
            bool releasing = Elapsed >= ReleaseAt;
            bool lake = lakeArtwork;
            float arc = Mathf.Sin(Mathf.PI * (releasing ? release : commonGather));
            float scatter = arc * .025f * sceneScale;
            float highlight = commonGather * (1 - release);
            float size = Mathf.Lerp(.0065f, .004f, release) * Mathf.Min(sceneScale, 1.5f);
            byte alpha = (byte)(255 * (1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.65f, 1, release))));

            // The wall can move between frames. Snapshot its transform only during release.
            var wall = releasing ? window.parent.localToWorldMatrix : Matrix4x4.identity;
            // Keep luminous rim beads readable as the same pool spreads
            // over a larger wall. Do not enlarge the photo in the hand.
            float rimBoost = lake && releasing
                ? Mathf.Clamp(Mathf.Sqrt(wall.MultiplyVector(Vector3.right).magnitude),1,1.8f) - 1 : 0;
            var wallRotation = releasing ? window.parent.rotation : Quaternion.identity;
            var origin = releasing ? window.localPosition : Vector3.zero;
            // Three turning streams share a basis. The offset vanishes at
            // both ends, preserving the palm and exact lake coordinates.
            float spread = .084f * Mathf.Clamp(sceneScale, .65f, 1.4f);
            var releaseAxis = cardRotation * Vector3.up;
            var landing = lake && releasing
                ? wall.MultiplyPoint3x4(origin + RoomWindowLandscape.LakePoint(.52f,.51f))
                : Vector3.zero;
            // Bend around the direction of flight even when the wall is off-axis.
            var flight = landing-particleAnchor;
            var side = cardRotation*Vector3.right;
            if(lake && releasing && flight.sqrMagnitude>.0001f){
                var lateral=Vector3.Cross(releaseAxis,flight);
                if(lateral.sqrMagnitude>.00001f)side=lateral.normalized;
                releaseAxis=Vector3.Cross(flight,side).normalized;
            }
            float opening=lake && releasing?Reveal:0;
            // Carry the last sparks to the widening banks as the mountain reflection emerges.
            float clearing=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.21f,.60f,opening));
            float soften=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.025f,.31f,opening));
            // Borrow a quarter of the photo for two helices around the palm.
            float charge=lake ? Mathf.SmoothStep(0,1,Mathf.InverseLerp(.54f,.84f,Elapsed))
                * (1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(ReleaseAt,1.33f,Elapsed))) : 0;
            for (int i = 0; i < ParticleBudget; i++)
            {
                float angle = i * 2.399963f;
                float start=lake && !releasing?.2f+PeelDelay(i):.2f;
                float gather=lake && !releasing?Mathf.SmoothStep(0,1,Mathf.InverseLerp(start,.85f,Elapsed)):commonGather;
                Vector3 held;
                if (lake)
                {
                    float h = imagePoints[i].y / .325f;
                    // Fold the light into three tapered filaments around a common axis.
                    float spiral = (i%3)*2.0943951f + 8*h + Elapsed*5 + .32f*Mathf.Sin(angle);
                    float radius = (.002f + .020f * (1 - 4 * h * h))*(.75f+.25f*Mathf.Cos(angle));
                    held = particleAnchor + cardRotation * new Vector3(radius * Mathf.Cos(spiral) + .018f * h,
                        .095f * h + .04f, radius * Mathf.Sin(spiral));
                }
                else
                {
                    var offset = new Vector3(Mathf.Cos(angle), Mathf.Sin(angle), Mathf.Sin(angle * .71f));
                    held = focus + offset * (.013f * sceneScale);
                }

                Vector3 position;
                float travel = release;
                float envelope = 0;
                float bank = 0;
                if (releasing)
                {
                    var target = wall.MultiplyPoint3x4(origin + scenePoints[i]);
                    if(lake){
                        int stream=i%3;
                        float seed=((i*37)%101)/100f;
                        float delay=.035f*stream+.22f*(.5f-imagePoints[i].y/.325f)+.047f*seed;
                        // A few leading points reach the waterline as it opens. Stagger
                        // their arrival to keep a visible path back to each turning stream.
                        float lead=i%4==0?seed:0;
                        float departure=ReleaseAt+delay*(1-.85f*lead);
                        float arrival=Duration-.35f*lead;
                        travel=Mathf.SmoothStep(0,1,Mathf.InverseLerp(departure,arrival,Elapsed));
                        envelope=4*travel*(1-travel);
                        // Each mote advances around the path at its own flight time.
                        float turn=stream*2.0943951f+travel*5.8f+.28f*(seed-.5f);
                        float radius=spread*envelope*(.84f+.16f*seed)*(1-.68f*lead);
                        var bend=side*Mathf.Cos(turn)+releaseAxis*(.68f*Mathf.Sin(turn));
                        // Keep the stream narrow in flight. Unfold into the
                        // wall only on approach so the photo grid stays hidden.
                        float unfold=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.58f,1,travel));
                        // The late motes skim the widening edge instead of
                        // scattering across the entire wall before it opens.
                        float fan=unfold*Mathf.Lerp(.26f*(1-lead),1,opening);
                        fan*=1-lead*(1-opening);
                        var destination=Vector3.Lerp(landing,target,fan);
                        if(clearing>0){
                            // Work in window coordinates so an oblique wall keeps its own rim.
                            float x=imagePoints[i].x*10, y=imagePoints[i].y*(2/.325f);
                            float edge=Mathf.Sqrt(x*x+y*y);
                            float approach=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.42f,.86f,travel));
                            bank=clearing*approach*(1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.83f,1,opening)));
                            float reach=(.81f+.18f*seed)/Mathf.Max(.18f,edge);
                            var shore=RoomWindowLandscape.LakePoint(.5f+.5f*x*reach,.5f+.5f*y*reach);
                            destination=Vector3.Lerp(destination,wall.MultiplyPoint3x4(origin+shore),bank);
                        }
                        // Draw the loose palm strands inward before they fan out at the wall.
                        var thread=Vector3.Lerp(held,particleAnchor+cardRotation*new Vector3(0,.04f,0),.86f*envelope);
                        position=Vector3.Lerp(thread,destination,travel)+bend*radius
                            +releaseAxis*(.115f*envelope);
                        // Break up the sampling lattice while it fans out, then
                        // settle each point back onto its own lake texel.
                        if(unfold>0 && unfold<1){
                            uint bits=unchecked((uint)(i+1)*2654435761u);
                            bits^=bits>>16;
                            bits=unchecked(bits*2246822519u);
                            var jitter=new Vector3((bits&255)-127.5f,((bits>>8)&255)-127.5f,0);
                            position+=cardRotation*jitter*(.00015f*4*unfold*(1-unfold));
                        }
                    }else{
                        position = Vector3.Lerp(held, target, release);
                        var direction = new Vector3(Mathf.Sin(angle), Mathf.Cos(angle), -1);
                        position += wallRotation * direction * scatter;
                    }
                }
                else
                {
                    var source = cardOrigin + cardRotation * (imagePoints[i] * sceneScale);
                    position = Vector3.Lerp(source, held, gather);
                }
                if (lake && !releasing)
                {
                    float phase = angle + Elapsed * 8;
                    position += cardRotation * new Vector3(Mathf.Cos(phase) * .035f,
                        .07f + .02f * Mathf.Sin(phase), 0) * (4*gather*(1-gather));
                    size=Elapsed<start?0:Mathf.Lerp(.009f,.00195f,gather);
                }

                var color = colors[i];
                if (lake && i % 13 == 0)
                    color = Color32.Lerp(color, new Color32(255, 190, 117, 255), releasing?1-travel:highlight);
                if(lake && releasing){
                    var tint=i%3==1?new Color32(255,199,126,255):new Color32(164,234,255,255);
                    color=Color32.Lerp(color,tint,.91f*envelope);
                    float glimmer=.5f+.5f*Mathf.Sin(angle+travel*19);
                    float spark=glimmer*glimmer*envelope;
                    color=Color32.Lerp(color,new Color32(255,252,223,255),spark*.66f);
                    float fade=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.74f,1,travel));
                    color.a=(byte)(255*(1-fade*opening)*(1-.81f*soften+.37f*bank*bank));
                    size = Mathf.Lerp(.0065f,.004f,travel)*(1-.70f*(1-travel))*(1+spark)*(1-.47f*soften+.24f*bank*bank);
                    size *= 1 + rimBoost * bank;
                }
                else color.a = alpha;
                // Keep a blue-white core between the two charged orbits.
                // Fade per mote as it leaves the palm, before the wall unfurls.
                if(lake && size>0 && i%4!=0){
                    float core = releasing ? 1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(0,.58f,travel))
                                           : Mathf.SmoothStep(0,1,Mathf.InverseLerp(.52f,1,gather));
                    float crest = .5f+.5f*Mathf.Cos(imagePoints[i].y*29f-Elapsed*10f);
                    size *= 1+core*(.18f+.63f*crest);
                    if(i%13!=0) color=Color32.Lerp(color,new Color32(131,229,255,color.a),core*(.4f+.47f*crest));
                }
                if(charge>0 && i%4==0){
                    // Interleave both strands by arc sample instead of stacking a row of pixels.
                    float h=(i/8+.5f)/(ParticleBudget/8)-.5f;
                    bool gold=(i&4)==0;
                    float phase=Elapsed*6f+h*8f+(gold?0:Mathf.PI);
                    float taper=1-4*h*h;
                    float reach=.021f+.033f*taper;
                    var orbit=particleAnchor+cardRotation*new Vector3(reach*Mathf.Cos(phase),
                        .046f+.142f*h,reach*Mathf.Sin(phase));
                    float mix=charge*(releasing?1:gather);
                    position=Vector3.Lerp(position,orbit,mix);
                    float wave=.5f+.5f*Mathf.Cos(phase*2-Elapsed*16f);
                    size=Mathf.Lerp(size,.0016f+taper*(.0021f+.0017f*wave),mix);
                    var tint=gold?new Color32(255,183,93,255):new Color32(92,227,255,255);
                    color=Color32.Lerp(color,Color32.Lerp(tint,new Color32(255,253,230,255),wave*wave*.72f),mix);
                }
                buffer[i].position = position;
                buffer[i].startSize = size*(1+(i%17==0?1.15f:.12f)*envelope);
                buffer[i].startColor = color;
                buffer[i].startLifetime = 10;
                buffer[i].remainingLifetime = 10;
            }
            particles.SetParticles(buffer,ParticleBudget);
        }
        public void Cancel(){Running=false;freshPalm=false;Elapsed=0;if(card)card.gameObject.SetActive(false);if(particles)particles.Clear();}
        void OnDisable(){Cancel();}
        void OnDestroy(){if(card)Destroy(card.gameObject);if(particles)Destroy(particles.gameObject);if(photo && !lakeArtwork)Destroy(photo);if(photoMaterial)Destroy(photoMaterial);if(particleMaterial)Destroy(particleMaterial);}
    }
}
