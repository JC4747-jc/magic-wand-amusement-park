using System.Collections.Generic;
using UnityEngine;

namespace MagicMR
{
    public sealed partial class ParkActor
    {
        readonly List<Transform> naturalPlantLeaves=new List<Transform>();
        readonly List<Quaternion> naturalPlantRestRotations=new List<Quaternion>();
        TextMesh plantSpeech;
        Transform plantMouth;
        Transform[] plantEyes;
        Vector3 plantMouthScale;
        Vector3[] plantCrownCorners;
        Transform plantStem;
        Bounds plantPetalBounds;
        void IncludeBloomTop(Camera viewer,Transform part,Bounds local,ref float screenTop)
        {
            var matrix=part.localToWorldMatrix;
            for(int i=0;i<8;i++){
                var corner=local.center+Vector3.Scale(local.extents,new Vector3((i&1)==0?-1:1,(i&2)==0?-1:1,(i&4)==0?-1:1));
                var q=viewer.WorldToViewportPoint(matrix.MultiplyPoint3x4(corner));
                if(q.z>viewer.nearClipPlane)screenTop=Mathf.Max(screenTop,q.y);
            }
        }
        Renderer plantSpeechRenderer;
        float plantCaptionGap, plantPanelHeight;
        Transform plantVoiceLine;
        float plantLineWidth;
        Vector3 plantCaptionAnchor;
        void BuildPlantDialogue(Bounds bounds)
        {
            // Small virtual face at pot height; reuse pooled lifetime and shared material.
            float unit=Mathf.Max(.01f,bounds.size.y*.055f);
            eyes.localPosition=new Vector3(bounds.center.x,bounds.min.y+bounds.size.y*.23f,bounds.center.z);
            float front=Mathf.Max(bounds.extents.x,bounds.extents.z)*.86f;
            plantEyes=new Transform[2];
            for(int i=0;i<2;i++) {
                float side=i==0?-1:1;
                plantEyes[i]=Part(eyes,"Plant eye",PrimitiveType.Sphere,new Vector3(side*unit*1.55f,unit*.65f,front),new Vector3(1.55f,1.7f,.85f)*unit,new Color(.98f,.96f,.84f),false);
                Part(plantEyes[i],"Plant pupil",PrimitiveType.Sphere,new Vector3(-side*.065f,0,.4f),new Vector3(.58f,.6f,.45f),new Color(.025f,.035f,.045f),false);
            }
            plantMouthScale=new Vector3(2.2f,.32f,.6f)*unit;
            plantMouth=Part(eyes,"Plant speaking mouth",PrimitiveType.Sphere,new Vector3(0,-unit,front),plantMouthScale,new Color(.115f,.025f,.04f),false);
            plantSpeech=new GameObject("Virtual plant dialogue").AddComponent<TextMesh>();
            plantSpeech.transform.SetParent(representationFit,false);
            plantCaptionAnchor=plantSpeech.transform.localPosition=new Vector3(bounds.center.x,bounds.max.y+unit*5,bounds.center.z);
            plantSpeech.richText=true;
            plantSpeech.text="A little light\nhelps me grow.\n<size=32><color=#9FE9C7>Virtual plant dialogue</color></size>";
            plantSpeech.fontSize=52;plantSpeech.characterSize=unit*.58f;plantSpeech.anchor=TextAnchor.MiddleCenter;
            plantSpeech.alignment=TextAlignment.Center;plantSpeech.color=new Color(1,.98f,.91f);
            plantSpeechRenderer=plantSpeech.GetComponent<Renderer>();
            var textBox=plantSpeechRenderer.localBounds;
            plantCaptionGap=unit*1.4f;
            plantPanelHeight=textBox.size.y+unit*1.6f;
            plantLineWidth=textBox.size.x*.78f;
            Part(plantSpeech.transform,"Plant speech panel",PrimitiveType.Cube,
                textBox.center+Vector3.forward*unit*.19f,new Vector3(textBox.size.x+unit*2,plantPanelHeight,unit*.12f),
                new Color(.025f,.105f,.09f),false);
            plantVoiceLine=Part(plantSpeech.transform,"Voice pulse",PrimitiveType.Cube,
                textBox.center+new Vector3(0,-plantPanelHeight*.44f,unit*.06f),
                new Vector3(plantLineWidth*.2f,unit*.32f,unit*.06f),new Color(.36f,1,.68f),false);
            plantSpeech.gameObject.SetActive(false);
            BuildPlantVoice();
        }
        void StepPlantDialogue(float now)
        {
            if(!plantSpeech)return;
            plantSpeech.gameObject.SetActive(state.awake);
            var viewer=Camera.main;
            if(viewer) {
                Vector3 facing=Vector3.ProjectOnPlane(viewer.transform.position-eyes.position,Vector3.up);
                if(facing.sqrMagnitude>.0001f)eyes.rotation=Quaternion.LookRotation(facing,Vector3.up);
            }
            if(state.awake&&plantCrownCorners!=null&&plantSpeechRenderer){
                // Rebuild from the fit anchor so a previous view's lift cannot accumulate.
                var caption=plantSpeech.transform;
                Vector3 position=representationFit.TransformPoint(plantCaptionAnchor);
                float top=float.NegativeInfinity,screenTop=float.NegativeInfinity;
                foreach(var corner in plantCrownCorners){
                    var point=branchRoot.TransformPoint(corner);
                    top=Mathf.Max(top,point.y);
                    if(!viewer)continue;
                    var projected=viewer.WorldToViewportPoint(point);
                    if(projected.z>viewer.nearClipPlane)screenTop=Mathf.Max(screenTop,projected.y);
                }
                float gap=plantCaptionGap*representationFit.lossyScale.y;
                position.y=top+gap;
                if(viewer){
                    // Keep the sign at the crown depth. Only lift it in screen space
                    // so a tall flower does not push the sign toward a high camera.
                    bool flowering=PlantBloomVisible && plantStem;
                    if(flowering){
                        IncludeBloomTop(viewer,plantStem,new Bounds(Vector3.zero,new Vector3(1,2,1)),ref screenTop);
                        foreach(var petal in plantPetals)IncludeBloomTop(viewer,petal,plantPetalBounds,ref screenTop);
                    }
                    caption.rotation=viewer.transform.rotation;
                    float depth=Vector3.Dot(position-viewer.transform.position,viewer.transform.forward);
                    float worldHeight=2*(viewer.orthographic?1:Mathf.Max(.01f,depth))/Mathf.Max(.01f,viewer.projectionMatrix.m11);
                    float magnification=Mathf.Clamp(worldHeight*.16f/Mathf.Max(.001f,plantPanelHeight*representationFit.lossyScale.y),.35f,2.2f);
                    if(flowering){
                        float room=Mathf.Clamp(1-screenTop-.035f,.11f,.16f);
                        magnification=Mathf.Min(magnification,worldHeight*room/Mathf.Max(.001f,plantPanelHeight*representationFit.lossyScale.y));
                    }
                    float reveal=plantVoiceStarted<0?1:Mathf.SmoothStep(.78f,1,(Time.unscaledTime-plantVoiceStarted)/.22f);
                    caption.localScale=Vector3.one*(magnification*reveal);
                }
                float half=plantPanelHeight*.5f*caption.lossyScale.y;
                position.y+=Mathf.Max(plantSpeechRenderer.bounds.extents.y,half);
                // At steep angles world-up alone leaves the panel over the foliage.
                if(viewer&&screenTop>0&&screenTop<1){
                    var center=viewer.WorldToViewportPoint(position);
                    if(center.z>viewer.nearClipPlane){
                        var edge=viewer.ViewportToWorldPoint(new Vector3(center.x,screenTop,center.z));
                        var up=viewer.transform.up;
                        position+=up*Mathf.Max(0,Vector3.Dot(edge-position,up)+half+gap*.5f);
                    }
                }
                caption.position=position;
            }
            StepPlantVoice();
            float syllable=PlantVoiceMouth;
            var pulse=plantVoiceLine.localScale;
            pulse.x=plantLineWidth*(.2f+.8f*syllable);
            plantVoiceLine.localScale=pulse;
            plantMouth.localScale=new Vector3(plantMouthScale.x*(1-.27f*syllable),plantMouthScale.y*(1+3.4f*syllable),plantMouthScale.z);
            // Each pupil inherits the eyelid compression, including during speech.
            float blink=1-Mathf.SmoothStep(0,1,Mathf.Abs(Mathf.Repeat(now,3.7f)-1.85f)/.105f);
            foreach(var eye in plantEyes) {
                var scale=eye.localScale;
                scale.y=scale.x*(1.7f/1.55f)*(1-.91f*blink);
                eye.localScale=scale;
            }
        }
        void BuildNaturalPlant()
        {
            var prefab=Resources.Load<GameObject>("MagicMR/NaturalModels/Haworthia");
            if(!prefab)throw new System.InvalidOperationException("Missing CC0 Haworthia; run NaturalPlantAssetBuilder.Run");
            var model=Instantiate(prefab,visual,false);
            branchRoot=model.transform.Find("Growth");
            if(!branchRoot)throw new System.InvalidOperationException("Natural plant growth pivot missing");
            var skin=branchRoot.GetComponentInChildren<SkinnedMeshRenderer>();
            if(!skin)throw new System.InvalidOperationException("Natural plant skinned foliage missing");
            var crown=NeutralGeometryBounds(skin);plantCrownCorners=new Vector3[8];
            for(int i=0;i<8;i++){
                var corner=crown.center+Vector3.Scale(crown.extents,new Vector3((i&1)==0?-1:1,(i&2)==0?-1:1,(i&4)==0?-1:1));
                plantCrownCorners[i]=branchRoot.InverseTransformPoint(skin.transform.TransformPoint(corner));
            }
            foreach(var node in skin.bones)
                if(node.name.StartsWith("Leaf_")) {naturalPlantLeaves.Add(node);naturalPlantRestRotations.Add(node.localRotation);}
            foreach(var renderer in model.GetComponentsInChildren<Renderer>())
            {
                body.Add(renderer);componentColors[renderer]=Color.white;
            }
            if(naturalPlantLeaves.Count!=40)throw new System.InvalidOperationException("Natural plant leaf hierarchy incomplete");
        }
        void StepNaturalPlant(float now)
        {
            // A juvenile rosette must remain visible above the unchanged pot rim.
            // Preserve the existing neutral (.45) and fully-grown silhouettes.
            float growth=Mathf.Clamp01(growthTime),juvenile=Mathf.Clamp01(growth/.45f);
            float height=growth<.45f?Mathf.Lerp(.48f,.7125f,juvenile):Mathf.Lerp(.7125f,1.4f,(growth-.45f)/.55f);
            branchRoot.localScale=new Vector3(Mathf.Lerp(.50f,1,juvenile),height,Mathf.Lerp(.50f,1,juvenile));
            for(int i=0;i<naturalPlantLeaves.Count;i++)
            {
                float unfolding=Mathf.Lerp(6,0,growthTime);
                float sway=Mathf.Sin(now*1.3f+i*.73f)*.3f;
                naturalPlantLeaves[i].localRotation=naturalPlantRestRotations[i]*Quaternion.Euler(unfolding+sway,0,0);
            }
        }
        void BuildNaturalBlossom()
        {
            plantFlower=new GameObject("Virtual Haworthia flower stalk").transform;
            plantFlower.SetParent(branchRoot,false);plantFlower.localPosition=Vector3.up*.06f;
            // Decorative bloom is explicitly virtual; its slender white flowers follow the plant's proportions.
            plantStem=Part(plantFlower,"Slender flower stem",PrimitiveType.Cylinder,Vector3.up*.10f,new Vector3(.003f,.10f,.003f),new Color(.27f,.34f,.13f),false);
            plantPetalBounds=ParkModelMeshes.Flower.bounds;
            for(int i=0;i<6;i++)
            {
                float angle=i*137.5f*Mathf.Deg2Rad;
                var flower=Part(plantFlower,"Tubular ivory blossom",PrimitiveType.Cube,
                    new Vector3(Mathf.Sin(angle)*.005f,.105f+i*.016f,Mathf.Cos(angle)*.005f),Vector3.one*.026f,new Color(.92f,.91f,.79f),false);
                flower.GetComponent<MeshFilter>().sharedMesh=ParkModelMeshes.Flower;
                flower.localRotation=Quaternion.Euler(60,i*137.5f,0);plantPetals.Add(flower);
            }
        }
    }
}
