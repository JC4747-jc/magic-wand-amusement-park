using UnityEngine;

namespace MagicMR
{
    public sealed partial class ParkActor
    {
        NaturalJellyfish naturalJellyfish;
        internal void FollowRoomPhotoPalm(Vector3 palm)
        {
            if(roomMagic && roomMagic.PhotoTransfer)roomMagic.PhotoTransfer.FollowPalm(palm);
        }
        void BuildNaturalJellyfish()
        {
            var prefab=Resources.Load<GameObject>("MagicMR/NaturalModels/Jellyfish");
            if(!prefab)throw new System.InvalidOperationException("Missing jellyfish lamp; run NaturalJellyfishAssetBuilder.Run");
            jellyfish=new GameObject("Virtual jellyfish lamp").transform;jellyfish.SetParent(visual,false);jellyfish.localPosition=Vector3.up*.6f;
            var model=Instantiate(prefab,jellyfish,false);naturalJellyfish=model.GetComponent<NaturalJellyfish>();
            if(!naturalJellyfish)throw new System.InvalidOperationException("Jellyfish motion driver missing");naturalJellyfish.Initialize();
        }
        void StepRoomJellyfish(float dt,float time)
        {
            if(!naturalJellyfish)return;naturalJellyfish.Step(dt,time,state.bubble);
            float fade=Mathf.SmoothStep(0,1,naturalJellyfish.Visibility);
            if(fade<=0){
                jellyfish.localPosition=Vector3.up*.6f;
                jellyfish.localRotation=Quaternion.identity;
                return;
            }
            // The shader narrows the bell at sin(phase)=1. Lag the lift
            // slightly, with a fast power stroke and longer recovery.
            float stroke=naturalJellyfish.Phase-.38f;
            float lift=.029f*Mathf.Sin(stroke)+.006f*Mathf.Sin(2*stroke);
            float drift=time*.48f;
            float forward=Mathf.Cos(2*drift),right=Mathf.Cos(drift);
            // Follow a curved ascent on summon and retrace it when dismissed.
            // Offset and speed both settle before the free swim takes over.
            float entry=1-fade;
            float curl=4*fade*entry;
            var arrival=new Vector3(.038f*curl,-.145f*entry,.022f*curl);
            jellyfish.localPosition=Vector3.up*.6f+arrival+fade*new Vector3(
                .07f*Mathf.Sin(drift),lift+.009f*Mathf.Sin(time*.8f),.035f*Mathf.Sin(2*drift));
            float lean=fade*(5f+1.5f*Mathf.Cos(stroke));
            jellyfish.localRotation=Quaternion.Euler(lean*forward+6*curl,0,-lean*right-12*curl);
        }
    }
}
