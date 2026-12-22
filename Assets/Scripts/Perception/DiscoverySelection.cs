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
            // Surviving IDs may move beyond the first page as models rotate.
            int length=candidates.Count;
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
        // Only a fresh observation of the same tracked pot may keep its manual button.
        // Never extrapolate a missing box or refresh the strong timestamp on weak evidence.
        const float ManualPlantFloor=.5f, MaxStrongAge=2.75f, MaxPlantGap=.7f;
        readonly Dictionary<DetectionMessage,(DetectionMessage strong,float time)> plantEvidence=
            new Dictionary<DetectionMessage,(DetectionMessage,float)>();

        static bool MatchesPot(DetectionMessage a,DetectionMessage b) {
            float w=System.Math.Min(a.x2,b.x2)-System.Math.Max(a.x1,b.x1);
            float h=System.Math.Min(a.y2,b.y2)-System.Math.Max(a.y1,b.y1);
            float area=(a.x2-a.x1)*(a.y2-a.y1)+(b.x2-b.x1)*(b.y2-b.y1);
            return w>0 && h>0 && w*h>=.6f*(area-w*h);
        }

        void RefreshList(float now) {
            Candidates.Clear();
            foreach(var pair in sources) {
                float age=now-sourceTimes[pair.Key];
                if(age>candidateLifetime)continue;
                foreach(var d in pair.Value) {
                    // Admit checks the strong deadline on every new observation.
                    // Give the last accepted sample its normal gap, even across a model rotation.
                    if(d.confidence>=minimumConfidence || (age<=MaxPlantGap && plantEvidence.ContainsKey(d)))
                        Candidates.Add(d);
                }
            }
        }

        bool Admit(DetectionFrameMessage frame,DetectionMessage d,string source,float now) {
            bool strong=d.confidence>=minimumConfidence;
            if(d.target_scene!="plant" || string.IsNullOrEmpty(frame.weights) ||
               d.track_scope!="session:left:temporal_iou")return strong;
            if(strong) {
                plantEvidence[d]=(d,now);
                return true;
            }
            if(d.confidence<ManualPlantFloor || !sources.TryGetValue(source,out var previous) ||
               now-sourceTimes[source]>MaxPlantGap)return false;
            foreach(var old in previous) {
                if(old.instance_id!=d.instance_id || !plantEvidence.TryGetValue(old,out var prior) ||
                   now-prior.time>MaxStrongAge || !MatchesPot(prior.strong,d))continue;
                plantEvidence[d]=prior;
                return true;
            }
            return false;
        }

        void RemoveExpiredSources(float now) {
            expiredSources.Clear();
            foreach(var pair in sourceTimes)if(now-pair.Value>candidateLifetime)expiredSources.Add(pair.Key);
            foreach(var source in expiredSources) {foreach(var d in sources[source])plantEvidence.Remove(d);sources.Remove(source);sourceTimes.Remove(source);sourceValidation.Remove(source);}
            expiredSources.Clear();
        }
        public void Tick(float now,bool busy) {
            RemoveExpiredSources(now);
            RefreshList(now);
            if(!Candidates.Exists(d=>d.instance_id==pendingId)) {pendingId=null;confirmations=0;}
            if(LockedId!=null && !busy && now-lastSeen>=exitWaitSeconds)Return(now);
        }
        public string Update(DetectionFrameMessage frame,float now,bool busy) {
            if(frame==null || frame.scene!="discovery" || frame.frame_id<=lastFrame)return null;
            RemoveExpiredSources(now);
            lastFrame=frame.frame_id;
            if(frame.status!="OK") {
                // Router errors can omit weights. In that case no cached choice is reliable.
                // Keep lock metadata until the normal timeout, without renewing lastSeen.
                foreach(var pair in sources) {
                    if(!string.IsNullOrEmpty(frame.weights) && frame.weights!=pair.Key)continue;
                    foreach(var stale in pair.Value)plantEvidence.Remove(stale);
                    pair.Value.Clear();
                }
                pendingId=null;
                confirmations=0;
                Tick(now,busy);
                return null;
            }
            string source=frame.weights??"default";var current=new List<DetectionMessage>();
            foreach(var d in frame.detections??System.Array.Empty<DetectionMessage>())
                if(ValidCandidate(d,frame.width,frame.height) && Admit(frame,d,source,now))current.Add(d);
            if(sources.TryGetValue(source,out var retired))
                foreach(var old in retired)if(!current.Contains(old))plantEvidence.Remove(old);
            sources[source]=current;sourceTimes[source]=now;
            sourceValidation[source]=frame.model_validation;
            RefreshList(now);
            if(LockedId!=null) {
                if(IsOtherSource(frame)) { Tick(now,busy);return null; }
                foreach(var d in current)if(d.confidence>=minimumConfidence && d.instance_id==LockedId && d.target_scene==LockedScene) {lastSeen=now;return null;}
                if(!busy && now-lastSeen>=exitWaitSeconds)Return(now);
                return null;
            }
            if(busy || !automatic || now<nextSwitch || Candidates.Count!=1 || Candidates[0].confidence<minimumConfidence) {pendingId=null;confirmations=0;return null;}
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
        public void Return(float now) {LockedId=null;LockedScene=null;lockedSource=null;pendingId=null;confirmations=0;Candidates.Clear();plantEvidence.Clear();sources.Clear();sourceTimes.Clear();sourceValidation.Clear();nextSwitch=now+cooldownSeconds;}
        // A new input stream may restart its frame counter. Ordinary Reset keeps ordering.
        public void ResetSession(float now) {Return(now);lastFrame=-1;}
    }
}
