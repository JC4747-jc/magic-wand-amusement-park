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
        // Queue IDs, not detections: a page change must always use the newest box.
        readonly List<string> waiting=new List<string>();
        readonly HashSet<string> hidden=new HashSet<string>();
        public bool HasMore => waiting.Count>0 && System.Array.IndexOf(Visible,null)<0;

        public void Reset() {
            System.Array.Clear(ids,0,Count);
            System.Array.Clear(Visible,0,Count);
            waiting.Clear();
            hidden.Clear();
        }

        // Only a deliberate click may displace live targets. A vacant slot is
        // still subject to the normal pinch guard, even during a page change.
        public void ShowMore(List<DetectionMessage> candidates,float now) {
            Refresh(candidates,now);
            if(!HasMore)return;
            int count=System.Math.Min(Count,waiting.Count);
            for(int i=0;i<count;i++) {
                waiting.Add(ids[i]);
                ids[i]=waiting[i];
            }
            waiting.RemoveRange(0,count);
            Refresh(candidates,now);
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
            hidden.Clear();
            for(int i=0;i<length;i++) {
                var d=candidates[i];
                if(System.Array.IndexOf(ids,d.instance_id)>=0)continue;
                int slot=System.Array.IndexOf(ids,null);
                if(slot<0) {
                    hidden.Add(d.instance_id);
                    continue;
                }
                ids[slot]=d.instance_id;
                Visible[slot]=d;
                lastVisible[slot]=now;
            }
            // Preserve queue order across model rotations, dropping expired IDs.
            for(int i=waiting.Count-1;i>=0;i--)
                if(!hidden.Remove(waiting[i]))waiting.RemoveAt(i);
            if(hidden.Count>0)foreach(var d in candidates)
                if(hidden.Remove(d.instance_id))waiting.Add(d.instance_id);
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

        // Sometimes YOLO returns the two individual pots AND their union.
        // Only reject the union when two distinct, similarly tall detections
        // explain opposite sides in this same image. Never infer missing boxes.
        public static bool SpansTwoPots(DetectionFrameMessage frame,DetectionMessage box) {
            if(frame==null || box==null || frame.detections==null || frame.detections.Length<3)return false;
            // Direct plant replies can omit target_scene; discovery replies cannot.
            bool direct=frame.scene=="plant";
            if(!direct && box.target_scene!="plant")return false;
            float width=box.x2-box.x1,height=box.y2-box.y1;
            string left=null,right=null;
            foreach(var part in frame.detections) {
                if(part==null || part.instance_id==box.instance_id || (!direct && part.target_scene!="plant") ||
                   part.confidence<ManualPlantFloor)continue;
                float w=part.x2-part.x1,h=part.y2-part.y1;
                if(w<.35f*width || w>.72f*width || h<.7f*height)continue;
                if(!ValidForScene(part,frame.width,frame.height,"plant"))continue;
                float overlapX=System.Math.Min(box.x2,part.x2)-System.Math.Max(box.x1,part.x1);
                float overlapY=System.Math.Min(box.y2,part.y2)-System.Math.Max(box.y1,part.y1);
                if(overlapX<=0 || overlapY<=0 || overlapX*overlapY<.85f*w*h)continue;
                float center=(part.x1+part.x2)*.5f-box.x1;
                if(center<=.36f*width)left=part.instance_id;
                if(center>=.64f*width)right=part.instance_id;
                if(left!=null && right!=null && left!=right)return true;
            }
            return false;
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
                if(ValidCandidate(d,frame.width,frame.height) && !SpansTwoPots(frame,d) && Admit(frame,d,source,now))current.Add(d);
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
               detection.instance_id!=LockedId || detection.target_scene!=LockedScene ||
               SpansTwoPots(frame,detection))return;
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
            return d!=null && ValidForScene(d,width,height,d.target_scene);
        }
        static bool ValidForScene(DetectionMessage d,int width,int height,string scene) {
            if(d==null || string.IsNullOrEmpty(d.instance_id) || width<=0 || height<=0)return false;
            if(scene!="lighter" && scene!="tree" && scene!="bugs" &&
               scene!="statue" && scene!="plant" && scene!="pet")return false;
            string label=string.IsNullOrWhiteSpace(d.class_name)?d.@class:d.class_name;
            if(SceneForClass(label)!=scene)return false;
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
