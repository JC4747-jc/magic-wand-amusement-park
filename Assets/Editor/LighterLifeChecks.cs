using System;
using System.Reflection;
using MagicMR;
using Perception;
using UnityEditor;
using UnityEngine;
using Mood = Perception.LighterLifeMotion.Mood;

public static class LighterLifeChecks
{
    static void Check(bool ok, string message)
    {
        if (!ok) throw new Exception("Life / " + message);
    }

    public static void Run()
    {
        Shader shader = Resources.Load<Shader>("LighterLife");
        Check(shader, "missing character shader");
        if (ShaderUtil.ShaderHasError(shader))
            foreach (var issue in ShaderUtil.GetShaderMessages(shader)) Debug.LogError(issue.message);
        Check(!ShaderUtil.ShaderHasError(shader), "character shader");
        foreach (int hz in new[]{ 30, 72, 90 }) CheckMotion(hz);
        CheckOrientation();
        CheckExit();
        Debug.Log("LIFE_GESTURE_EXIT_MOTION_TILT_PASS");
    }

    static void CheckMotion(int hz)
    {
        var m = new LighterLifeMotion();
        float dt = 1f / hz;
        Vector3 position = Vector3.zero;
        void Move(float seconds, Vector3 velocity, float tilt = 0)
        {
            for (int i = 0; i < Mathf.RoundToInt(seconds * hz); i++)
            {
                position += velocity * dt;
                m.Step(position, 0, tilt, dt);
            }
        }
        void Expect(Mood mood) => Check(m.State == mood, hz + " Hz expected " + mood + " got " + m.State);
        for (int n = 0; n < hz * 9; n++)
            m.Step(new Vector3(.0007f * Mathf.Sin(n), 0, 0), 0, 0, dt);
        Expect(Mood.Sleepy);
        Move(.55f, Vector3.right * .091f); Expect(Mood.Walk);
        Move(.45f, Vector3.right * .28f); Expect(Mood.Run);
        Move(.25f, Vector3.zero); Expect(Mood.Brake);
        Move(.42f, Vector3.zero); Expect(Mood.Idle);
        Move(.24f, Vector3.zero, -21); Expect(Mood.Balance);
        Move(.24f, Vector3.zero, 43); Expect(Mood.Alarm);
        Move(.23f, Vector3.zero); Expect(Mood.Relief);
        Move(.40f, Vector3.up * .13f); Expect(Mood.Lifted);
        for (int s = 1; s <= 4; s++)
            Move(.2f, Vector3.right * (s % 2 == 1 ? .39f : -.39f));
        Expect(Mood.Dizzy);
        Move(1.05f, Vector3.zero); Expect(Mood.Lifted);
        Move(.40f, Vector3.down * .13f); Expect(Mood.Land);
        Move(.48f, Vector3.zero); Expect(Mood.Relief);
        m.Step(Vector3.right * 2, 0, 0, dt); Expect(Mood.Idle);
        Check(m.Gait == 0 && m.Shake == 0, "lost pose carried motion");
    }

    static void CheckOrientation()
    {
        var fit = new LifeCasing();
        var image = new byte[2560 * 480];
        Vector2 centre = new(320, 240);
        foreach (float tilt in new[]{ -46f, 0, 24, 51 })
        {
            Array.Clear(image, 0, image.Length);
            Vector2 up = new Vector2(.28f, -.96f) * 90;
            Vector2 right = new Vector2(.96f, .28f) * 106;
            float a = tilt * Mathf.Deg2Rad;
            Vector2 axis = Mathf.Sin(a)*right + Mathf.Cos(a)*up;
            Vector2 across = new(-axis.y, axis.x);
            for (int y = 170; y < 310; y++)
            for (int x = 250; x < 390; x++)
            {
                Vector2 d = new Vector2(x, y) - centre;
                if (Mathf.Abs(Vector2.Dot(d, axis.normalized)) <= .37f * axis.magnitude &&
                    Mathf.Abs(Vector2.Dot(d, across.normalized)) < 14)
                    image[(479-y)*2560+x*4+2] = 182;
            }
            Check(fit.Fit(image, 2560, centre, up, right, out float result, out _) &&
                Mathf.Abs(tilt - result) < 3, "camera roll / tilt " + tilt + " vs " + result);
        }
        Array.Clear(image, 0, image.Length);
        Check(!fit.Fit(image, 2560, centre, Vector2.up*80, Vector2.right*85, out _, out _), "empty frame");
    }

    static void CheckExit()
    {
        var body = GameObject.CreatePrimitive(PrimitiveType.Cube);
        try
        {
            new GameObject("AgencyEyes").transform.SetParent(body.transform, false);
            var editor = body.AddComponent<RealityEditor>();
            if (!Application.isPlaying)
                typeof(RealityEditor).GetMethod("Awake", BindingFlags.Instance | BindingFlags.NonPublic).Invoke(editor, null);
            var renderer = body.GetComponent<Renderer>();
            editor.PhysicalLife = true;
            editor.ApplyDimension(EditDimension.Agency, Vector3.zero, false);
            editor.EnsureVisible();
            Check(!renderer.enabled && !body.transform.GetChild(0).gameObject.activeSelf, "duplicate virtual torso");
            editor.TriggerScale();
            Check(renderer.enabled && editor.ActiveDimension == EditDimension.Scale, "switching to scale");
            editor.TriggerAgency();
            editor.ResetTarget();
            Check(renderer.enabled && editor.ActiveDimension == EditDimension.None &&
                body.transform.localScale == Vector3.one, "Reset");
        }
        finally { UnityEngine.Object.DestroyImmediate(body); }
    }
}
