using System.Collections.Generic;
using UnityEngine;

namespace MagicMR
{
    public enum PrismSpell { Plain, Ember, Awake, Bloom, Grow, Cutaway }

    // All shapes share a physical origin at the centre of the original 80 mm lighter.
    public sealed class PrismSpecimen
    {
        public readonly Transform Root;
        readonly Transform flower, leaves, blossom, inside;
        readonly List<Material> materials = new List<Material>();
        readonly Shader shader;
        const string Steel = "#94BBD4", Brass = "#FFBF54", Ink = "#253459";
        static readonly Vector3 Units = new Vector3(.025f,.08f,.012f);

        public PrismSpecimen(Transform parent, Shader ink, Mesh[] meshes, GameObject flowerAsset)
        {
            shader = ink;
            Root = Child(parent,"Prism");
            var shell = Child(Root,"Casing");
            shell.localScale = Units;
            foreach (var mesh in meshes)
            {
                var part = Child(shell,mesh.name);
                part.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh;
                var r = part.gameObject.AddComponent<MeshRenderer>();
                bool body = mesh.name=="RoundedBody";
                string tint = body ? "#318BE6" : mesh.name switch
                {
                    "SerratedWheel" => Brass, "WindShield" => Steel, "ThumbLever" => "#FF6959", _ => Ink
                };
                Paint(r,tint,body ? 0 : 1);
            }
            flower = Object.Instantiate(flowerAsset,Root,false).transform;
            leaves = flower.Find("Leaves");
            blossom = flower.Find("Blossom");
            // The green casing forms the stem. Only the new growth needs extra geometry.
            flower.Find("Stem").gameObject.SetActive(false);
            flower.localPosition = Vector3.down*.023f;
            foreach (var r in flower.GetComponentsInChildren<MeshRenderer>())
                Paint(r, r.name=="Leaves" ? "#58DD98" : r.name=="LayeredPetals" ? "#FF6792" : Brass,2);
            inside = Object.Instantiate(Resources.Load<GameObject>("MagicMR/LighterInterior"),Root,false).transform;
            inside.Find("TransparentShell").gameObject.SetActive(false);
            inside.Find("Mechanism/ReservoirSkin").gameObject.SetActive(false);
            foreach (var r in inside.GetComponentsInChildren<MeshRenderer>())
            {
                string name = r.name;
                string tint = name.Contains("Butane") ? "#26D7E2" :
                    name.Contains("Ceramic") ? "#FFE8BD" :
                    name.Contains("Spring") || name.Contains("Valve") || name=="FuelPickup" ? Brass :
                    name.Contains("Lead") || name.Contains("Button") ? "#FF6650" : Steel;
                Paint(r,tint,3);
            }
            Contact(new Vector2(-.27f,-.28f));
            Draw(PrismSpell.Plain,0,0);
        }

        static Transform Child(Transform parent,string name)
        {
            var t = new GameObject(name).transform;
            t.SetParent(parent,false);
            return t;
        }

        void Paint(MeshRenderer r,string tint,int part)
        {
            ColorUtility.TryParseHtmlString(tint,out var color);
            var m = new Material(shader);
            m.SetColor("_Tint",color);
            m.SetFloat("_Part",part);
            r.sharedMaterial = m;
            materials.Add(m);
        }

        public void Contact(Vector2 point)
        {
            var origin = new Vector2(Mathf.Clamp(point.x,-.42f,.42f),Mathf.Clamp(point.y,-.42f,.19f));
            foreach (var m in materials) m.SetVector("_Origin",new Vector4(origin.x,origin.y,0,0));
        }

        static float Ramp(float x,float a,float b) => Mathf.SmoothStep(0,1,Mathf.InverseLerp(a,b,x));

        public void Draw(PrismSpell spell,float seconds,float clock)
        {
            float style = spell==PrismSpell.Plain ? 0 : Ramp(seconds,0,.64f);
            float t = Ramp(seconds,.46f,2.15f);
            bool bloom = spell==PrismSpell.Bloom;
            bool cut = spell==PrismSpell.Cutaway;
            bool grow = cut || spell==PrismSpell.Grow;
            float scale = grow ? 1+Ramp(seconds,.46f,cut ? 1.08f : 2.15f)*.72f : 1;
            float breath = spell==PrismSpell.Awake ? .025f*t*Mathf.Sin(clock*3.25f) : 0;
            Root.localScale = new Vector3(1-breath*.6f,1+breath,1)*scale;
            Root.localPosition = Vector3.up*((Root.localScale.y-1)*.04f);
            flower.gameObject.SetActive(bloom && t>.14f);
            if (bloom)
            {
                leaves.localScale = new Vector3(.01f+.99f*Ramp(t,.14f,.66f),1,.01f+.99f*Ramp(t,.14f,.66f));
                float open = Ramp(t,.38f,.99f);
                blossom.localScale = Vector3.one*(.001f+open*1.34f);
                blossom.localRotation = Quaternion.Euler(12+25*open,0,0)*Quaternion.Euler(0,clock*6,0);
            }
            inside.gameObject.SetActive(cut && t>.01f);
            if (cut) t=Ramp(seconds,1.05f,2.15f);
            var phase = new Vector4((int)spell,style,t,clock);
            foreach (var m in materials) m.SetVector("_Pulse",phase);
        }

        public void Dispose()
        {
            foreach (var m in materials) Object.Destroy(m);
        }
    }
}
