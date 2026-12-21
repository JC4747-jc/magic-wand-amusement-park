using MagicMR;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using UnityEngine.XR;

[DefaultExecutionOrder(900)]
public sealed class PrismDemo : MonoBehaviour
{
    public Shader ink;
    public Mesh[] meshes;
    public GameObject flower;
    public Perception.StereoYoloLocator stereo;
    public Camera viewer;
    public const float Full = 2.15f;

    static readonly string[] Labels = {"BASE","EMBER","ALIVE","BLOOM","GROW","INSIDE","AUTO","TRACK"};
    readonly Image[] tiles = new Image[8];
    readonly RectTransform[] lines = new RectTransform[8];
    static readonly Color Panel = new Color(.037f,.062f,.14f,.95f);
    static readonly Color Active = new Color(.065f,.37f,.42f,.98f);
    Transform stage, mount;
    PrismSpecimen specimen;
    PrismSpell spell, next;
    float age, dwell, elapsed, turn, away;
    int hover=-1;
    bool auto, returning, pressed, ready, loading;
    Vector2 point = new Vector2(-.27f,-.28f);
    Renderer[] original;
    GestureManager gestures;

    void Start()
    {
        stage = new GameObject("Prism stage").transform;
        mount = new GameObject("Specimen mount").transform;
        specimen = new PrismSpecimen(mount,ink,meshes,flower);
        if (stereo)
        {
            original=stereo.lighter.GetComponentsInChildren<Renderer>(true);
            gestures=GestureManager.Instance;
            gestures.SetEnabledDimensions(EnabledDimensions.All);
            gestures.PresentEdit = Cast;
            stereo.DismissPresentation = ClearSpecimen;
            mount.gameObject.SetActive(false);
        }
        else
        {
            PicoVideoSeeThrough.ConfigurePxrManagerForVst();
            StartCoroutine(PicoVideoSeeThrough.EnableWithRetry());
            mount.SetParent(stage,false);
            mount.localPosition=Vector3.down*.059f;
            mount.localScale=Vector3.one*2.08f;
            auto=true;
            Select(1);
        }
        Centre();
        MakeMenu();
    }

    void Centre()
    {
        var eye=viewer.transform;
        stage.SetPositionAndRotation(eye.position+eye.forward*.68f,Quaternion.LookRotation(eye.forward,Vector3.up));
    }

    void Cast(EditDimension d,Vector3 hand,bool valid)
    {
        if (!stereo.InteractionReady) return;
        if (d==EditDimension.Appearance && valid) point=stereo.lighter.InverseTransformPoint(hand);
        switch(d)
        {
            case EditDimension.Appearance: Select(1); break;
            case EditDimension.Agency: Select(2); break;
            case EditDimension.Deconstruction: Select(3); break;
            case EditDimension.Scale: Select(next==PrismSpell.Grow ? 5 : 4); break;
        }
    }

    bool ClearSpecimen()
    {
        if (next == PrismSpell.Plain && spell == PrismSpell.Plain) return false;
        auto = false;
        Select(0);
        return true;
    }

    void Select(int index)
    {
        if (index==7)
        {
            if (SceneManager.sceneCountInBuildSettings<2 || loading) return;
            loading=true;
            SceneManager.LoadSceneAsync(stereo ? 0 : 1);
            return;
        }
        if(index==6) { auto=true; index=1; }
        elapsed=0;
        next=(PrismSpell)index;
        returning=age>0;
        if(!returning) Begin();
    }

    void Begin()
    {
        age=0;
        returning=false;
        spell=next;
        specimen.Contact(point);
    }

    void LateUpdate()
    {
        if (loading) return;
        var eye=viewer.transform;
        float dt=Time.deltaTime;
        if (Vector3.Angle(eye.forward,stage.position-eye.position)>58 ||
            Vector3.Distance(eye.position,stage.position) is <.36f or >1.15f) away+=dt;
        else away=0;
        if (away>.9f || Time.timeSinceLevelLoad<.55f) { Centre(); away=0; }
        InputStep(dt);
        if (stereo)
        {
            if (ready!=stereo.InteractionReady)
            {
                ready=stereo.InteractionReady;
                mount.gameObject.SetActive(ready);
                if(!ready) { next=PrismSpell.Plain; Begin(); }
            }
            if(!ready) return;
            foreach (var r in original) if(r) r.forceRenderingOff=true;
            var anchor=stereo.lighter;
            mount.SetPositionAndRotation(anchor.position,anchor.rotation);
            mount.localScale=Vector3.one*(anchor.lossyScale.y/.08f);
        }
        else
        {
            elapsed+=dt;
            if(auto && elapsed>=5.6f) Select((int)next%5+1);
            mount.localRotation=Quaternion.Euler(0,180+turn+Mathf.Sin(Time.time*.85f)*16,0);
        }
        if(returning)
        {
            age-=dt*3.8f;
            if(age<=0) Begin();
        }
        else if(spell!=PrismSpell.Plain) age=Mathf.Min(Full,age+dt);
        specimen.Draw(spell,age,Time.time);
    }

    void InputStep(float dt)
    {
        var keyboard=Keyboard.current;
        if(!stereo && keyboard!=null)
        {
            for(int i=0;i<=5;i++)
                if(keyboard[i==0 ? Key.Digit0 : (Key)((int)Key.Digit1+i-1)].wasPressedThisFrame) { auto=false; Select(i); }
            if(keyboard.spaceKey.wasPressedThisFrame) Select(6);
            turn+=dt*95*(keyboard.leftArrowKey.isPressed ? 1 : keyboard.rightArrowKey.isPressed ? -1 : 0);
        }
        var device=InputDevices.GetDeviceAtXRNode(XRNode.RightHand);
        device.TryGetFeatureValue(UnityEngine.XR.CommonUsages.triggerButton,out bool trigger);
        int over=-1;
        Ray ray=new Ray(viewer.transform.position,viewer.transform.forward);
        bool click=false;
#if UNITY_EDITOR
        if(Mouse.current!=null)
        {
            ray=viewer.ScreenPointToRay(Mouse.current.position.ReadValue());
            click=Mouse.current.leftButton.wasPressedThisFrame;
        }
#endif
        for(int i=0;i<tiles.Length;i++)
        {
            if(!tiles[i]) continue;
            var tile=tiles[i].rectTransform;
            if(new Plane(tile.forward,tile.position).Raycast(ray,out float distance) &&
                tile.rect.Contains(tile.InverseTransformPoint(ray.GetPoint(distance)))) over=i;
        }
        if(hover!=over) { hover=over; dwell=0; }
        if(over>=0 && dwell<1)
        {
#if !UNITY_EDITOR
            dwell+=dt/(over==7 ? 1.65f : .9f);
#endif
            if(click || (trigger && !pressed) || dwell>=1)
            {
                dwell=1;
                auto=false;
                Select(over);
            }
        }
        else if(!stereo && over<0 && trigger && !pressed)
        {
            auto=false;
            Select((int)next%5+1);
        }
        pressed=trigger;
        for(int i=0;i<tiles.Length;i++)
        {
            if(!tiles[i]) continue;
            tiles[i].color=(i==(int)next || (i==6 && auto)) ? Active : Panel;
            lines[i].localScale=new Vector3(i==over ? Mathf.Clamp01(dwell) : 0,1,1);
        }
    }

    static RectTransform Rect(Transform parent,string caption,float x,float y,float w,float h)
    {
        var t=new GameObject(caption,typeof(RectTransform)).GetComponent<RectTransform>();
        t.SetParent(parent,false);
        t.anchoredPosition=new Vector2(x,y);
        t.sizeDelta=new Vector2(w,h);
        return t;
    }

    void MakeMenu()
    {
        var canvas=Rect(stage,"Prism controls",0,0,1120,180).gameObject.AddComponent<Canvas>();
        canvas.renderMode=RenderMode.WorldSpace;
        canvas.worldCamera=viewer;
        canvas.transform.localScale=Vector3.one*.00062f;
        canvas.transform.localPosition=Vector3.down*(stereo ? .285f : .207f);
        var font=Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
        for(int i=stereo ? 7 : 0;i<8;i++)
        {
            if(!stereo && i==7 && SceneManager.sceneCountInBuildSettings<2) break;
            string label=stereo ? "GALLERY" : Labels[i];
            float x=stereo ? 0 : (i-3.5f)*133;
            var tile=Rect(canvas.transform,label,x,0,126,78);
            tiles[i]=tile.gameObject.AddComponent<Image>();
            var title=Rect(tile,"Label",0,1,126,74).gameObject.AddComponent<Text>();
            title.font=font;
            title.fontSize=24;
            title.text=label;
            title.alignment=TextAnchor.MiddleCenter;
            lines[i]=Rect(tile,"Dwell",0,-34,126,6);
            lines[i].gameObject.AddComponent<Image>().color=new Color(1,.71f,.30f);
        }
    }

    void OnApplicationPause(bool paused)
    {
        if(!paused && stage && !stereo) { Centre(); PicoVideoSeeThrough.OnApplicationResumed(); }
    }

    void OnDestroy()
    {
        if(stereo && stereo.DismissPresentation==ClearSpecimen) stereo.DismissPresentation=null;
        if(gestures) gestures.PresentEdit=null;
        specimen?.Dispose();
        if(stage) Destroy(stage.gameObject);
        if(stereo && mount) Destroy(mount.gameObject);
    }
}
