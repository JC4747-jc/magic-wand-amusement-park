using System.Collections.Generic;
using UnityEngine;

namespace MagicMR
{
    public sealed partial class ParkActor
    {
        Transform naturalTreeGrowth;
        Renderer naturalTreeLeaves;
        SkinnedMeshRenderer treeBranchSkin;
        SkinnedMeshRenderer seasonTreeLeaves,willowTreeLeaves,willowTreeBranches;
        WillowCanopyData willowCanopy;
        bool willowMeshApplied;
        float treeGustUntil=float.PositiveInfinity;
        Transform treeChestLid;
        Transform[] treeChestCoins;
        float treeChestOpen;
        Renderer treeScarRenderer;
        static Vector3 RestingTreeCoin(int index)
        {
            // Keep both rows in display order so coins cannot cross during the lift.
            return index<4 ? new Vector3((index-1.5f)*.026f,.012f,-.014f)
                           : new Vector3((index-5)*.028f,.012f,.016f);
        }
        Transform BuildTreeChest(){
            var chest=new GameObject("Reward chest").transform;chest.SetParent(visual,false);chest.localPosition=new Vector3(.2f,.015f,0);
            var wood=new Color(.25f,.12f,.055f);var brass=new Color(.56f,.38f,.14f);
            Part(chest,"Chest floor",PrimitiveType.Cube,new Vector3(0,.004f,0),new Vector3(.12f,.008f,.1f),wood,false);
            foreach(float z in new[]{-.046f,.046f})Part(chest,"Front/back wall",PrimitiveType.Cube,new Vector3(0,.025f,z),new Vector3(.12f,.05f,.008f),wood,false);
            foreach(float x in new[]{-.056f,.056f})Part(chest,"Side wall",PrimitiveType.Cube,new Vector3(x,.025f,0),new Vector3(.008f,.05f,.084f),wood,false);
            treeChestCoins=new Transform[7];
            for(int i=0;i<treeChestCoins.Length;i++)
                treeChestCoins[i]=Part(chest,"Treasure coin",PrimitiveType.Cylinder,RestingTreeCoin(i),new Vector3(.022f,.002f,.022f),brass,false);
            treeChestLid=new GameObject("Hinged lid").transform;treeChestLid.SetParent(chest,false);treeChestLid.localPosition=new Vector3(0,.05f,.05f);
            Part(treeChestLid,"Lid wood",PrimitiveType.Cube,new Vector3(0,.008f,-.05f),new Vector3(.126f,.016f,.106f),wood,false);
            foreach(float x in new[]{-.04f,.04f}){
                foreach(float z in new[]{-.051f,.051f})Part(chest,"Brass strap",PrimitiveType.Cube,new Vector3(x,.025f,z),new Vector3(.009f,.05f,.003f),brass,false);
                Part(treeChestLid,"Lid strap",PrimitiveType.Cube,new Vector3(x,.009f,-.05f),new Vector3(.009f,.019f,.108f),brass,false);
            }
            Part(chest,"Clasp",PrimitiveType.Cube,new Vector3(0,.037f,-.052f),new Vector3(.018f,.025f,.006f),brass,false);
            // Share the authored finish without instantiating materials per coin.
            var treasure = Resources.Load<Material>("MagicMR/WillowTreasure");
            if (treasure && treasure.shader.isSupported)
            {
                var finish = new MaterialPropertyBlock();
                foreach (var part in chest.GetComponentsInChildren<Renderer>(true))
                {
                    bool metal = part.name == "Brass strap" || part.name == "Lid strap" || part.name == "Clasp";
                    part.sharedMaterial = treasure;
                    part.GetPropertyBlock(finish);
                    finish.SetFloat("_Finish",part.name == "Treasure coin" ? 2 : metal ? 1 : 0);
                    part.SetPropertyBlock(finish);
                }
            }
            return chest;
        }
        Mesh willowTrails;
        MeshRenderer willowTrailRenderer;

        void OnDestroy()
        {
            if (!willowTrails) return;
            if (Application.isPlaying) Destroy(willowTrails);
            else DestroyImmediate(willowTrails);
        }

        void BuildWillowTrails()
        {
            // Both tapered strokes share one plane and one head-centred orientation.
            const int steps = 25;
            var vertices = new Vector3[4 * (steps + 1)];
            var triangles = new int[12 * steps];
            int index = 0;
            for (int side = 0; side < 2; side++)
            for (int j = 0; j <= steps; j++)
            {
                float t = j / (float)steps;
                float angle = side * Mathf.PI + t * 2.35f;
                var radial = new Vector3(Mathf.Cos(angle), Mathf.Sin(angle), 0);
                float radius = Mathf.Lerp(.018f, .023f, t);
                float halfWidth = .0033f * Mathf.SmoothStep(0, 1, t * 2.2f) * Mathf.SmoothStep(0, 1, (1-t)*6);
                int v = 2 * (side * (steps + 1) + j);
                vertices[v] = radial * (radius - halfWidth);
                vertices[v+1] = radial * (radius + halfWidth);
                if (j == steps) continue;
                triangles[index++] = v; triangles[index++] = v+1; triangles[index++] = v+2;
                triangles[index++] = v+2; triangles[index++] = v+1; triangles[index++] = v+3;
            }
            willowTrails = new Mesh { name="Willow trails", vertices=vertices, triangles=triangles };
            willowTrails.RecalculateNormals();
            var strokes = new GameObject("Willow trails");
            strokes.transform.SetParent(scar, false);
            strokes.transform.localPosition = Vector3.forward * .006f;
            strokes.AddComponent<MeshFilter>().sharedMesh = willowTrails;
            willowTrailRenderer = strokes.AddComponent<MeshRenderer>();
            willowTrailRenderer.sharedMaterial = sharedMaterial;
            willowTrailRenderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            willowTrailRenderer.receiveShadows = false;
        }
        void StepBarkMark(float now)
        {
            if (!treeScarRenderer) return;
            bool visible = magicTree && state.scar && !state.sealedTree;
            float breath = visible ? .5f + .5f * Mathf.Sin(now * 2.5f) : 0f;
            treeScarRenderer.GetPropertyBlock(block);
            block.SetFloat("_Breath", breath);
            treeScarRenderer.SetPropertyBlock(block);
            if (!visible) return;

            if (!willowTrailRenderer) BuildWillowTrails();
            var trails = willowTrailRenderer.transform;
            var spin = Quaternion.AngleAxis(now * 95f, Vector3.forward);
            var tilt = Quaternion.identity;
            // Keep the paired arcs readable at a distance without moving the mark off the bark.
            // Use the head centre for both eyes and cap the size relative to the tree.
            var viewer = Camera.main;
            float magnification = 1f;
            if (viewer && !viewer.orthographic)
            {
                var toViewer = viewer.transform.position - scar.position;
                float distance = toViewer.magnitude;
                // Tip only the light arcs towards a grazing view. Leave the bark decal fixed.
                var localView = scar.InverseTransformDirection(toViewer.normalized);
                if (localView.z > 0f)
                {
                    var facing = Quaternion.FromToRotation(Vector3.forward, localView);
                    float weight = Mathf.SmoothStep(0f, .85f, 1f - localView.z);
                    tilt = Quaternion.Slerp(Quaternion.identity, facing, weight);
                }
                float radius = scar.TransformVector(Vector3.right * .021f).magnitude;
                magnification = Mathf.Clamp(distance * .027f / Mathf.Max(radius, .0001f), 1f, 4.5f);
            }
            trails.localRotation = tilt * spin;
            trails.localScale = Vector3.one * (magnification * Mathf.Lerp(.82f, 1f, breath));
            block.Clear();
            block.SetColor("_BaseColor", Color.Lerp(new Color(1.9f,.76f,.17f), new Color(2.4f,1.52f,.49f), breath));
            willowTrailRenderer.SetPropertyBlock(block);
        }
        void StepWillowEffects(float dt,float now){
            StepBarkMark(now);
            treeChestOpen=Mathf.MoveTowards(treeChestOpen,magicTree&&state.rewarded?1:0,dt/.65f);
            if(!treeChestLid)return;
            treeChestLid.localRotation=Quaternion.Euler(Mathf.SmoothStep(0,1,treeChestOpen)*105,0,0);
            // Wait for the lid to clear before lifting the existing coins above the rim.
            for(int i=0;i<treeChestCoins.Length;i++)
            {
                // The higher row leads, then the front fans out only above the rim.
                bool front=i<4;
                float lift=Mathf.SmoothStep(0,1,Mathf.InverseLerp(front ? .57f:.5f,front?1f:.94f,treeChestOpen));
                var pose=RestingTreeCoin(i);
                pose.y=Mathf.Lerp(pose.y,front ? .071f:.101f,lift);
                if(front) pose.x=Mathf.Lerp(pose.x,(i-1.5f)*.028f,Mathf.SmoothStep(0,1,Mathf.InverseLerp(.84f,1,lift)));
                else pose.z=Mathf.Lerp(pose.z,.003f,Mathf.SmoothStep(0,1,Mathf.InverseLerp(.6f,1,lift)));
                treeChestCoins[i].SetLocalPositionAndRotation(pose,Quaternion.Euler(-68*lift,0,0));
            }
        }
        readonly List<Transform> treeEyelids=new List<Transform>();
        readonly List<Vector3> treeEyeScales=new List<Vector3>();
        LineRenderer treeSmile;
        readonly Transform[] seedLeaves=new Transform[2];
        float faceUnit, treeWakeTime = -1f, lastTreeJoy = -1f;

        void BuildSeasonTreeFace() {
            var anchor=naturalTreeGrowth.Find("FantasyScarAnchor");
            // Fit the expression to the tree, independently of the tiny bark decal.
            float unit=faceUnit=.033f;
            eyes.SetParent(anchor,false);
            eyes.localPosition=Vector3.forward*unit*.91f;
            foreach(float side in new[]{-1f,1f}) {
                var eye=Part(eyes,"Tree eye",PrimitiveType.Sphere,
                    new Vector3(side*.97f,.48f,.08f)*unit,new Vector3(1.18f,1.42f,.58f)*unit,new Color(2.5f,2.12f,1.48f),false);
                var pupil=Part(eye,"Tree pupil",PrimitiveType.Sphere,new Vector3(-side*.035f,0,.39f),
                    new Vector3(.59f,.66f,.49f),new Color(.045f,.022f,.012f),false);
                Part(pupil,"Tree glint",PrimitiveType.Sphere,new Vector3(.12f,.18f,.45f),
                    new Vector3(.32f,.24f,.27f),new Color(4f,3.6f,2.5f),false);
                treeEyelids.Add(eye);treeEyeScales.Add(eye.localScale);
            }
            // A shallow seed shell connects both eyes to the bark from oblique views.
            Part(eyes,"Seed rim",PrimitiveType.Sphere,new Vector3(0,0,-.64f)*unit,
                new Vector3(4.52f,3.77f,1.22f)*unit,new Color(1.52f,.69f,.14f),false);
            Part(eyes,"Seed heart",PrimitiveType.Sphere,new Vector3(0,0,-.45f)*unit,
                new Vector3(4.17f,3.44f,1.04f)*unit,new Color(.31f,.105f,.033f),false);
            foreach(float side in new[]{-1f,1f}){
                var leaf=Part(eyes,"Seed leaf",PrimitiveType.Sphere,
                    new Vector3(side*.61f,2.04f,-.48f)*unit,new Vector3(1.74f,.74f,.42f)*unit,
                    side<0?new Color(.33f,.89f,.12f):new Color(.72f,1.52f,.2f),false);
                seedLeaves[side<0?0:1]=leaf;
                leaf.localRotation=Quaternion.Euler(0,0,side*32f);
            }
            treeSmile=new GameObject("Tree smile").AddComponent<LineRenderer>();
            treeSmile.transform.SetParent(eyes,false);
            treeSmile.useWorldSpace=false;treeSmile.positionCount=9;
            treeSmile.numCapVertices=4;treeSmile.sharedMaterial=sharedMaterial;
            var tint=new MaterialPropertyBlock();tint.SetColor("_BaseColor",new Color(3.4f,2.35f,.8f));treeSmile.SetPropertyBlock(tint);
            PoseTreeSmile(0);
        }
        void PoseTreeSmile(float joy) {
            if(joy==lastTreeJoy)return;
            lastTreeJoy=joy;
            for(int i=0;i<9;i++){
                float x=(i-4)*.25f;
                treeSmile.SetPosition(i,new Vector3(x*(.48f+.39f*joy),-.73f+(.45f*x*x-.25f)*joy,.16f)*faceUnit);
            }
        }
        void StepSeasonTreeFace(float now) {
            if(!state.awake||magicTree){treeWakeTime=-1f;return;}
            if(treeWakeTime<0)treeWakeTime=now;
            float elapsed=now-treeWakeTime;
            float opening=Mathf.SmoothStep(.08f,1,elapsed/.32f);
            // Delay the first blink until the smile has settled.
            float blink=1-Mathf.Pow(Mathf.Max(0,-Mathf.Cos(elapsed*1.6f)),24)*.9f;
            // The line width uses world units, unlike the points on the smile.
            treeSmile.widthMultiplier=faceUnit*.32f*Mathf.Abs(eyes.lossyScale.x);
            float aperture=opening*blink;
            float spring=Mathf.Sin(elapsed*11f)*Mathf.Exp(-elapsed*3.4f);
            for(int i=0;i<treeEyelids.Count;i++)
            {
                treeEyelids[i].localScale=Vector3.Scale(treeEyeScales[i],new Vector3(1,aperture,Mathf.Lerp(.18f,1f,aperture)));
                float lift=32f+spring*16f+(1-blink)*4f;
                seedLeaves[i].localRotation=Quaternion.Euler(0,0,i==0?-lift:lift);
            }
            PoseTreeSmile(Mathf.SmoothStep(0,1,(elapsed-.16f)/.45f));
        }
        readonly List<Quaternion> treeBranchRest=new List<Quaternion>();
        public Vector3 TreeScarWorldPosition=>scar?scar.position:transform.position;
        void BuildNaturalTreeMark()
        {
            var anchor=naturalTreeGrowth.Find("FantasyScarAnchor");var prefab=Resources.Load<GameObject>("MagicMR/NaturalModels/TreeScar");
            if(!anchor||!prefab)throw new System.InvalidOperationException("Missing surface-fitted fantasy bark mark; run NaturalTreeMarkAssetBuilder.Run");
            scar=Instantiate(prefab,anchor,false).transform;scar.name="Virtual scar";
            treeScarRenderer=scar.GetComponentInChildren<Renderer>();
        }
        void BuildNaturalTree()
        {
            var prefab=Resources.Load<GameObject>("MagicMR/NaturalModels/SmallTree");
            if(!prefab)throw new System.InvalidOperationException("Missing CC0 small tree; run NaturalTreeAssetBuilder.Run");
            var model=Instantiate(prefab,visual,false);naturalTreeGrowth=model.transform.Find("TreeGrowth");
            var transforms=model.GetComponentsInChildren<Transform>();
            for(int i=0;i<5;i++)
            {
                Transform bone=null;foreach(var t in transforms)if(t.name=="Branch_"+i.ToString("D2")){bone=t;break;}
                if(!bone)throw new System.InvalidOperationException("Tree wind sector missing");
                branches.Add(bone);treeBranchRest.Add(bone.localRotation);
            }
            foreach(var renderer in model.GetComponentsInChildren<Renderer>())
            {
                body.Add(renderer);componentColors[renderer]=Color.white;
                if(renderer.sharedMaterial.shader.name=="MagicMR/NaturalTreeLeaves")naturalTreeLeaves=renderer;
            }
            if(!naturalTreeGrowth||!naturalTreeLeaves)throw new System.InvalidOperationException("Tree growth/season representation missing");
            var leafSkin=naturalTreeLeaves as SkinnedMeshRenderer;
            foreach(var skin in model.GetComponentsInChildren<SkinnedMeshRenderer>())if(skin!=leafSkin)treeBranchSkin=skin;
            if(!leafSkin||!treeBranchSkin)throw new System.InvalidOperationException("Tree canopy skin missing");
            seasonTreeLeaves=leafSkin;
            willowCanopy=Resources.Load<WillowCanopyData>("MagicMR/NaturalModels/WillowCanopy");
            if(!willowCanopy||!willowCanopy.leaves||!willowCanopy.branches||!willowCanopy.leafMaterial)
                throw new System.InvalidOperationException("Authored willow canopy missing; run WillowCanopyAssetBuilder.Run");
            SkinnedMeshRenderer Canopy(string name,Mesh mesh,Material material,Transform[] bones){
                var skin=new GameObject(name).AddComponent<SkinnedMeshRenderer>();skin.transform.SetParent(naturalTreeGrowth,false);
                skin.sharedMesh=mesh;skin.sharedMaterial=material;skin.bones=bones;skin.rootBone=naturalTreeGrowth;skin.quality=SkinQuality.Bone2;
                float radius=Mathf.Max(mesh.bounds.min.magnitude,mesh.bounds.max.magnitude)*1.3f;skin.localBounds=new Bounds(Vector3.zero,Vector3.one*radius*2);
                skin.enabled=false;body.Add(skin);componentColors[skin]=Color.white;return skin;
            }
            willowTreeLeaves=Canopy("Willow leaves",willowCanopy.leaves,willowCanopy.leafMaterial,leafSkin.bones);
            willowTreeBranches=Canopy("Willow branches",willowCanopy.branches,treeBranchSkin.sharedMaterial,treeBranchSkin.bones);
            // Thin twigs lose contrast at distance. Keep the shared trunk material untouched.
            componentColors[willowTreeBranches]=new Color(2.2f,2.35f,2.5f,1);
        }
        void ApplyTreeCanopyVariant()
        {
            if(!willowCanopy||!naturalTreeLeaves||willowMeshApplied==magicTree)return;
            willowMeshApplied=magicTree;
            seasonTreeLeaves.enabled=treeBranchSkin.enabled=!magicTree;
            willowTreeLeaves.enabled=willowTreeBranches.enabled=magicTree;
            naturalTreeLeaves=magicTree?willowTreeLeaves:seasonTreeLeaves;
            ApplyComponentColors(styleMix*2);
        }
        void ApplyNaturalTreeGrowth()
        {
            if(naturalTreeGrowth)naturalTreeGrowth.localScale=Vector3.one*(Mathf.Lerp(.78f,1.26f,growthTime)/.996f);
        }
        void ApplyNaturalTreeSeason()
        {
            if(!naturalTreeLeaves)return;
            float season=Mathf.Repeat(seasonTime,1)*4;
            // Retain original albedo in summer. Autumn changes hue through luminance, preserving photographed detail.
            float fall=Mathf.SmoothStep(0,1,Mathf.InverseLerp(1f,2f,season));
            float spring=1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(0,.8f,season));
            float winter=Mathf.SmoothStep(0,1,Mathf.InverseLerp(2f,3f,season));
            float recovery=Mathf.SmoothStep(0,1,Mathf.InverseLerp(3.5f,4,season));
            float coverage=Mathf.Lerp(Mathf.Lerp(1,.025f,winter),1,recovery);
            Color tint=Color.Lerp(new Color(.33f,.49f,.14f),new Color(.95f,.48f,.08f),fall);
            float mix=Mathf.Max(spring*.45f,fall*.92f)*(1-recovery);
            // Willow keeps its existing appearance. The seasonal tree grows
            // from sparse new foliage to its complete photographed canopy.
            if(!magicTree)EvaluateSeasonTreeFoliage(season,out coverage,out tint,out mix);
            naturalTreeLeaves.GetPropertyBlock(block);
            block.SetColor("_SeasonTint",tint);
            block.SetFloat("_SeasonMix",mix);
            block.SetFloat("_LeafCoverage",coverage);
            block.SetFloat("_WillowNightFill",magicTree?Mathf.Clamp01(styleMix*2):0);
            block.SetFloat("_ToonMix",magicTree?0:Mathf.Clamp01(styleMix*2));naturalTreeLeaves.SetPropertyBlock(block);
        }
        static void EvaluateSeasonTreeFoliage(float season,out float coverage,out Color tint,out float mix)
        {
            float earlySpring=1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(0,.8f,season));
            float autumn=Mathf.SmoothStep(0,1,Mathf.InverseLerp(1,2,season));
            float winter=Mathf.SmoothStep(0,1,Mathf.InverseLerp(2,3,season));
            float springReturn=Mathf.SmoothStep(0,1,Mathf.InverseLerp(3.5f,4,season));
            coverage=Mathf.Lerp(Mathf.Lerp(Mathf.Lerp(1,.45f,earlySpring),.025f,winter),.45f,springReturn);
            // Fade petals into young leaves before revealing the summer photograph.
            float flush=1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.42f,.94f,season));
            float newLeaves=Mathf.Max(flush,springReturn)*.94f;
            float autumnLeaves=autumn*(1-springReturn)*.92f;
            mix=newLeaves+autumnLeaves;
            // Cool the last retained leaves only after the main autumn shedding.
            float frost=Mathf.SmoothStep(0,1,Mathf.InverseLerp(2.55f,3f,season));
            var lateTint=Color.Lerp(new Color(.95f,.48f,.08f),new Color(.61f,.78f,.88f),frost);
            var petal=new Color(1f,.47f,.64f);
            float bud=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.09f,.49f,season))*(1-autumn);
            var fresh=Color.Lerp(petal,new Color(.51f,.96f,.39f),bud);
            tint=mix>.00001f?(fresh*newLeaves+lateTint*autumnLeaves)/mix:fresh;
        }
        void ResetNaturalTreePose()
        {
            ApplyTreeCanopyVariant();
            treeChestOpen=0;StepWillowEffects(0,0);
            for(int i=0;i<branches.Count&&i<treeBranchRest.Count;i++)branches[i].localRotation=treeBranchRest[i];
            ApplyNaturalTreeGrowth();ApplyNaturalTreeSeason();
        }
    }
}
