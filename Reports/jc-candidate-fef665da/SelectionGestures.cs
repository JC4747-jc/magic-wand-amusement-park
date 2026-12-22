// Offline composition test, not ParkController dispatch, scene rendering or XR.
using System;
using System.Globalization;
using System.IO;
using System.Linq;
using MagicMR;
using Perception;
using UnityEngine;
using Sample = MagicMR.TabletopGestureRules.Sample;

static class SelectionGestures {
    static void Require(bool value, string message) {
        if (!value) throw new InvalidOperationException(message);
    }

    static void CheckGesture(bool park, EditDimension expected, bool interrupted) {
        var rules = new TabletopGestureRules(continuousPalm: park);
        int count = 0;
        void Step(float t, float pinch=.09f, bool point=false, bool palm=false, bool fist=false,
                  float x=0, float y=0) {
            var action = rules.Step(new Sample {
                time=t, pinch=pinch, pointing=point, open=palm, fist=fist,
                index=new Vector3(x,y,0), palm=new Vector3(x,y,0), swipeAxis=Vector3.right
            });
            if (action == EditDimension.None) return;
            Require(action == expected && !interrupted, "wrong or interrupted action: "+action);
            count++;
        }
        float gap = interrupted ? .25f : 0;
        switch (expected) {
            case EditDimension.Appearance:
                Step(0, .018f); Step(.06f, .018f);
                Require(count==0,"pinch fired before release");
                Step(.10f+gap, palm:true);
                break;
            case EditDimension.Agency:
                for (int i=0;i<=48;i++) {
                    double angle = 2*Math.PI*i/48;
                    Step(i/48f+(i>=24?gap:0), point:true,
                         x:.05f*(float)Math.Cos(angle), y:.05f*(float)Math.Sin(angle));
                }
                break;
            case EditDimension.Rule:
                for (int i=0;i<=8;i++)
                    Step(.02f*i+(i>=4?gap:0), palm:true, x:.021f*i);
                break;
            case EditDimension.Deconstruction:
                Step(0, fist:true); Step(.05f, fist:true);
                Require(count==0,"fist fired before opening");
                Step(.10f+gap, palm:true);
                break;
        }
        Require(count == (interrupted ? 0 : 1), expected+" unexpected count "+count);
    }

    static void CheckSelection(string line) {
        var v = line.Split('\t');
        var selected = new DetectionMessage {
            target_scene=v[0], class_name=v[1], instance_id=v[2], confidence=float.Parse(v[3]),
            x1=float.Parse(v[4]), y1=float.Parse(v[5]), x2=float.Parse(v[6]), y2=float.Parse(v[7])
        };
        var frame = new DetectionFrameMessage {
            scene="discovery", weights="replay", status="OK", model_validation=v[10],
            width=int.Parse(v[8]), height=int.Parse(v[9]), detections=new[]{selected}
        };
        var policy = new DiscoverySelection();
        for (int i=0;i<5;i++) {
            frame.frame_id++;
            Require(policy.Update(frame,.3f*i,false)==null && policy.LockedId==null,"pending auto-selected");
        }
        Require(policy.Choose(selected.instance_id,1.21f,true)==null,"busy selection");
        var slots = new DiscoveryButtonSlots();
        // Eight synthetic distractors exercise a full menu, not recognition performance.
        var first = Enumerable.Range(0,8).Select(i=>new DetectionMessage {
            instance_id="other:"+i, target_scene="pet", class_name="Dog", confidence=.85f,
            x1=i*50, y1=10, x2=i*50+30, y2=45
        }).ToList();
        frame.frame_id++;
        frame.detections=first.Concat(new[]{selected}).ToArray();
        policy.Update(frame,1.3f,false);
        slots.Refresh(policy.Candidates,1.3f);
        Require(slots.HasMore && !slots.Visible.Contains(selected),"unexpected first page");
        slots.ShowMore(policy.Candidates,1.31f);
        Require(slots.Visible.Contains(selected),"missing ninth item");
        Require(policy.Choose(selected.instance_id,1.32f,false)==v[0],"manual route");
        frame.frame_id++;
        frame.detections=first.ToArray();
        policy.Update(frame,1.4f,false);
        slots.Refresh(policy.Candidates,1.4f);
        Require(!slots.Visible.Contains(selected) && !slots.HasMore,"stale item visible");
        policy.Tick(3.4f,false);
        Require(policy.LockedId==null,"expired target remained locked");
        policy.ResetSession(4);
        slots.Reset();
        Require(policy.Candidates.Count==0 && slots.Visible.All(d=>d==null),"session reset");
        Console.WriteLine(v[0]+": pending automatic route blocked, manual ninth choice, withdrawal, expiry, reset PASS");
    }

    static void Main(string[] args) {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        var rows = File.ReadAllLines(args[0]);
        Require(rows.Length==2,"input count");
        foreach (var line in rows) CheckSelection(line);
        foreach (bool park in new[]{false,true}) {
            foreach (var action in new[]{EditDimension.Appearance,EditDimension.Agency,
                                          EditDimension.Rule,EditDimension.Deconstruction}) {
                CheckGesture(park,action,false);
                CheckGesture(park,action,true);
            }
            Console.WriteLine((park?"Park":"Lighter")+" rules: four complete gestures and four gap controls PASS");
        }
    }
}
