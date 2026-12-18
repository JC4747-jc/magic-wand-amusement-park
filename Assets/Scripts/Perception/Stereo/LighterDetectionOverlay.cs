using System.Collections.Generic;
using UnityEngine;

namespace Perception
{
    // Diagnostic only: never writes to the target or changes tracking eligibility.
    public sealed class LighterDetectionOverlay : MonoBehaviour
    {
        readonly List<LineRenderer> boxes = new List<LineRenderer>();
        readonly Vector3[] corners = new Vector3[4], cross = new Vector3[5];
        LineRenderer marker;
        Material material;
        float expires;
        int count;

        LineRenderer MakeLine(string label, Color color)
        {
            if (material == null)
            {
                var shader = Resources.Load<Shader>("MagicMR/HandSpell");
                if (shader == null)
                {
                    Debug.LogError("[DetectionOverlay] Missing Resources/MagicMR/HandSpell shader; overlay disabled.");
                    enabled = false;
                    return null;
                }
                material = new Material(shader);
            }
            var go = new GameObject(label);
            go.transform.SetParent(transform, false);
            var line = go.AddComponent<LineRenderer>();
            line.sharedMaterial = material;
            line.useWorldSpace = true;
            line.startWidth = line.endWidth = .0015f;
            line.startColor = line.endColor = color;
            // The Resources shader is included in Android builds and reads vertex colours.
            line.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            line.receiveShadows = false;
            return line;
        }

        public void BeginFrame()
        {
            foreach (var box in boxes) box.enabled = false;
            count = 0;
            expires = Time.realtimeSinceStartup + .35f;
        }

        public static Vector3 Project(Vector2 pixel, float depth, Vector4 k, Pose camera, Pose head)
        {
            var optical = new Vector3((pixel.x-k.z)*depth/k.x, (pixel.y-k.w)*depth/k.y, depth);
            return head.position + head.rotation * StereoFusionGeometry.OpticalToHead(optical, camera);
        }

        public void Box(Rect rect, float depth, bool measured, Vector4 k, Pose camera, Pose head, bool local = false)
        {
            if (!enabled) return;
            if (count == boxes.Count)
            {
                var created = MakeLine("YOLO detection", Color.green);
                if (created == null) return;
                boxes.Add(created);
            }
            var line = boxes[count++];
            line.startColor = line.endColor = local ? Color.magenta : measured ? Color.green : Color.yellow;
            line.enabled = true;
            line.positionCount = 4; line.loop = true;
            corners[0] = Project(rect.min, depth, k, camera, head);
            corners[1] = Project(new Vector2(rect.xMax,rect.yMin), depth, k, camera, head);
            corners[2] = Project(rect.max, depth, k, camera, head);
            corners[3] = Project(new Vector2(rect.xMin,rect.yMax), depth, k, camera, head);
            line.SetPositions(corners);
        }

        public void Placement(Vector3 point, bool visible)
        {
            if (!enabled) return;
            if (marker == null && visible) marker = MakeLine("Applied lighter position", Color.cyan);
            if (marker == null) return;
            bool wasVisible = marker.enabled;
            if (wasVisible != visible) marker.enabled = visible;
            if (!visible || (wasVisible && marker.positionCount == 5 && cross[2] == point)) return;
            marker.positionCount = 5;
            cross[0] = point-Vector3.right*.012f;
            cross[1] = point+Vector3.right*.012f;
            cross[2] = point;
            cross[3] = point-Vector3.up*.012f;
            cross[4] = point+Vector3.up*.012f;
            marker.SetPositions(cross);
        }

        void Update()
        {
            if (count > 0 && Time.realtimeSinceStartup > expires)
            {
                foreach (var box in boxes) box.enabled = false;
                count = 0;
            }
        }
        void OnDisable()
        {
            foreach (var box in boxes) box.enabled = false;
            if (marker != null) marker.enabled = false;
        }
        void OnDestroy() { if (material != null) Destroy(material); }
    }
}
