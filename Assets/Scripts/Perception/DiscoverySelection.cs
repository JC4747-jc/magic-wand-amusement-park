using System.Collections.Generic;
using Perception;

namespace MagicMR {
    // Reserve the position, never the detection. A missing candidate must
    // immediately stop accepting input while the user's pinch is in flight.
    internal sealed class DiscoveryButtonSlots {
        public const int Count=8;
        const float HoldSeconds=.7f;
        readonly string[] ids=new string[Count];
        readonly float[] lastVisible=new float[Count];
        public readonly DetectionMessage[] Visible=new DetectionMessage[Count];

        public void Reset() {
            System.Array.Clear(ids,0,Count);
            System.Array.Clear(Visible,0,Count);
        }

        public void Refresh(List<DetectionMessage> candidates,float now) {
            System.Array.Clear(Visible,0,Count);
            int length=System.Math.Min(Count,candidates.Count);
            // Keep surviving targets in place before allocating any new ones.
            for(int i=0;i<length;i++) {
                int slot=System.Array.IndexOf(ids,candidates[i].instance_id);
                if(slot>=0) {
                    Visible[slot]=candidates[i];
                    lastVisible[slot]=now;
                }
            }
            for(int slot=0;slot<Count;slot++)
                if(Visible[slot]==null && now-lastVisible[slot]>=HoldSeconds)ids[slot]=null;
            for(int i=0;i<length;i++) {
                var d=candidates[i];
                if(System.Array.IndexOf(ids,d.instance_id)>=0)continue;
                int slot=System.Array.IndexOf(ids,null);
                if(slot<0)break;
                ids[slot]=d.instance_id;
                Visible[slot]=d;
                lastVisible[slot]=now;
            }
        }
    }

    // Recognition only: this policy never creates an anchor or claims depth readiness.
    public sealed class DiscoverySelection {
        public float minimumConfidence=.65f,stableSeconds=.8f,cooldownSeconds=2f,exitWaitSeconds=2f;
        public int minimumFrames=3;
        public bool automatic=true;
        public string LockedId {get;private set;}
        public string LockedScene {get;private set;}
        public readonly List<DetectionMessage> Candidates=new List<DetectionMessage>();
        string lockedSource;
        public string LockedValidation => lockedSource!=null && sourceValidation.TryGetValue(lockedSource,out var marker) ? marker : null;
        // Discovery rotates models. A different model cannot confirm or lose this target.
        public bool IsOtherSource(DetectionFrameMessage frame) =>
            LockedId!=null && !string.IsNullOrEmpty(lockedSource) &&
            !string.IsNullOrEmpty(frame.weights) && frame.weights!=lockedSource;
        string pendingId;float pendingSince,lastSeen,nextSwitch;int confirmations;
        long lastFrame=-1;
        readonly Dictionary<string,List<DetectionMessage>> sources=new Dictionary<string,List<DetectionMessage>>();
        readonly Dictionary<string,float> sourceTimes=new Dictionary<string,float>();
        readonly Dictionary<string,string> sourceValidation=new Dictionary<string,string>();
        readonly List<string> expiredSources=new List<string>();
        public float candidateLifetime=3f;
        void RemoveExpiredSources(float now) {
            expiredSources.Clear();
            foreach(var pair in sourceTimes)if(now-pair.Value>candidateLifetime)expiredSources.Add(pair.Key);
            foreach(var source in expiredSources) {sources.Remove(source);sourceTimes.Remove(source);sourceValidation.Remove(source);}
            expiredSources.Clear();
        }
        public void Tick(float now,bool busy) {
            RemoveExpiredSources(now);
            Candidates.Clear();
            foreach(var pair in sources)if(now-sourceTimes[pair.Key]<=candidateLifetime)Candidates.AddRange(pair.Value);
            if(!Candidates.Exists(d=>d.instance_id==pendingId)) {pendingId=null;confirmations=0;}
            if(LockedId!=null && !busy && now-lastSeen>=exitWaitSeconds)Return(now);
        }
        public string Update(DetectionFrameMessage frame,float now,bool busy) {
            if(frame==null || frame.scene!="discovery" || frame.status!="OK" || frame.frame_id<=lastFrame)return null;
            RemoveExpiredSources(now);
            lastFrame=frame.frame_id;
            string source=frame.weights??"default";var current=new List<DetectionMessage>();
            foreach(var d in frame.detections??System.Array.Empty<DetectionMessage>())
                if(ValidCandidate(d,frame.width,frame.height) && d.confidence>=minimumConfidence)current.Add(d);
            sources[source]=current;sourceTimes[source]=now;
            sourceValidation[source]=frame.model_validation;
            Candidates.Clear();foreach(var pair in sources)if(now-sourceTimes[pair.Key]<=candidateLifetime)Candidates.AddRange(pair.Value);
            if(LockedId!=null) {
                if(IsOtherSource(frame)) { Tick(now,busy);return null; }
                foreach(var d in current)if(d.instance_id==LockedId && d.target_scene==LockedScene) {lastSeen=now;return null;}
                if(!busy && now-lastSeen>=exitWaitSeconds)Return(now);
                return null;
            }
            if(busy || !automatic || now<nextSwitch || Candidates.Count!=1) {pendingId=null;confirmations=0;return null;}
            var candidate=Candidates[0];
            foreach(var pair in sources)if(pair.Value.Exists(d=>d.instance_id==candidate.instance_id) && !AllowsAutomaticRouting(sourceValidation[pair.Key],candidate.target_scene)) {pendingId=null;confirmations=0;return null;}
            if(pendingId!=candidate.instance_id) {pendingId=candidate.instance_id;pendingSince=now;confirmations=1;return null;}
            if(!current.Exists(d=>d.instance_id==candidate.instance_id))return null;
            confirmations++;
            if(confirmations<minimumFrames || now-pendingSince<stableSeconds)return null;
            return Choose(candidate.instance_id,now,false);
        }
        // A confirmed spatial observation may sustain a manual selection below the
        // candidate threshold. It must never admit, switch or resurrect a candidate.
        public void ConfirmSelectedDepth(DetectionFrameMessage frame,DetectionMessage detection,float now) {
            if(LockedId==null || lockedSource==null || frame==null || frame.frame_id!=lastFrame ||
               frame.scene!="discovery" || frame.status!="OK" || frame.weights!=lockedSource ||
               !ValidCandidate(detection,frame.width,frame.height) || detection.confidence<.5f ||
               detection.instance_id!=LockedId || detection.target_scene!=LockedScene)return;
            lastSeen=now;
        }
        public string Choose(string id,float now,bool busy) {
            Tick(now,busy);
            if(busy || now<nextSwitch)return null;
            foreach(var d in Candidates)if(d.instance_id==id) {
                lockedSource=null;
                foreach(var pair in sources)
                    if(pair.Value.Contains(d)) {lockedSource=pair.Key=="default"?null:pair.Key;break;}
                LockedId=id;LockedScene=d.target_scene;lastSeen=now;nextSwitch=now+cooldownSeconds;
                pendingId=null;confirmations=0;return LockedScene;
            }
            return null;
        }
        static bool AllowsAutomaticRouting(string validation,string targetScene) {
            // Keep the frozen lighter policy; non-fire candidates need a validated model.
            if(targetScene!="lighter" && !string.IsNullOrEmpty(validation) &&
               validation.IndexOf("UNVALIDATED",System.StringComparison.OrdinalIgnoreCase)>=0)return false;
            return AllowsAutomaticRouting(validation);
        }
        public static bool AllowsAutomaticRouting(string validation) {
            // Legacy lighter and explicit simulation streams have no marker.
            if(string.IsNullOrEmpty(validation))return true;
            string marker=validation.ToUpperInvariant();
            return !marker.Contains("REJECTED") && !marker.Contains("PENDING") &&
                   !marker.Contains("PILOT") && !marker.Contains("RESEARCH") &&
                   !marker.Contains("EXPERIMENTAL");
        }
        static string CanonicalClass(string name) {
            string value=(name??"").Trim().ToLowerInvariant().Replace("_","").Replace(" ","");
            return value=="sculpture"?"statue":value;
        }
        static string SceneForClass(string name) {
            switch(CanonicalClass(name)) {
                case "lighter":return "lighter";
                case "tree":return "tree";
                case "cockroach":case "spider":return "bugs";
                case "statue":case "sculpture":case "bronzebeast":return "statue";
                case "pottedplant":return "plant";
                case "cat":case "dog":return "pet";
                default:return null;
            }
        }
        public static bool ValidCandidate(DetectionMessage d,int width,int height) {
            if(d==null || string.IsNullOrEmpty(d.instance_id) || width<=0 || height<=0)return false;
            if(d.target_scene!="lighter" && d.target_scene!="tree" && d.target_scene!="bugs" &&
               d.target_scene!="statue" && d.target_scene!="plant" && d.target_scene!="pet")return false;
            string label=string.IsNullOrWhiteSpace(d.class_name)?d.@class:d.class_name;
            if(SceneForClass(label)!=d.target_scene)return false;
            if(!string.IsNullOrWhiteSpace(d.class_name) && !string.IsNullOrWhiteSpace(d.@class) && CanonicalClass(d.@class)!=CanonicalClass(d.class_name))return false;
            return float.IsFinite(d.confidence) && d.confidence>=0 && d.confidence<=1 &&
                   float.IsFinite(d.x1) && float.IsFinite(d.y1) && float.IsFinite(d.x2) && float.IsFinite(d.y2) &&
                   d.x1>=0 && d.y1>=0 && d.x1<d.x2 && d.y1<d.y2 && d.x2<=width && d.y2<=height;
        }
        public void Return(float now) {LockedId=null;LockedScene=null;lockedSource=null;pendingId=null;confirmations=0;Candidates.Clear();sources.Clear();sourceTimes.Clear();sourceValidation.Clear();nextSwitch=now+cooldownSeconds;}
        // A new input stream may restart its frame counter. Ordinary Reset keeps ordering.
        public void ResetSession(float now) {Return(now);lastFrame=-1;}
    }
}
