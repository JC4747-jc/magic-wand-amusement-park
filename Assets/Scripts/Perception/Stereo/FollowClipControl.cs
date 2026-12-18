using System;
using System.IO;
using UnityEngine;
using UnityEngine.XR;

namespace Perception
{
    // Development APK only. No storage polling or persistent "record on launch" setting.
    internal sealed class FollowClipControl
    {
        FollowClip session;
        float statusUntil;
        string status;
#if UNITY_ANDROID && DEVELOPMENT_BUILD && !UNITY_EDITOR
        float pressedAt = -1;
        bool latched;
#endif
        public FollowClip Active => session != null && session.Recording ? session : null;
        public string Hud => Active != null ? $"REC {session.Count} pairs  drop {session.Dropped}\n" :
            session != null ? "Saving clip...\n" : Time.realtimeSinceStartup < statusUntil ? status : "";

        public void Stop(string reason)
        {
            Active?.Stop(Time.realtimeSinceStartup, reason);
#if UNITY_ANDROID && DEVELOPMENT_BUILD && !UNITY_EDITOR
            pressedAt = -1;
#endif
        }

        public void OnSummon()
        {
#if UNITY_ANDROID && DEVELOPMENT_BUILD && !UNITY_EDITOR
            // For hands-only sessions, consume a recent one-shot ADB request at summon.
            try
            {
                string token = Path.Combine(Application.persistentDataPath, "follow-clip.request");
                if (!File.Exists(token)) return;
                double age = (DateTime.UtcNow - File.GetLastWriteTimeUtc(token)).TotalSeconds;
                File.Delete(token);
                if (age >= -1 && age <= 60) Start();
            }
            catch (Exception ex) { Error(ex); }
#endif
        }

        void Start()
        {
            if (session != null) return;
            session = new FollowClip(Application.persistentDataPath, Time.realtimeSinceStartup);
            Debug.Log("[FollowClip] recording " + session.DirectoryPath);
        }

        void Error(Exception ex)
        {
            statusUntil = Time.realtimeSinceStartup + 5;
            status = "Clip failed - check storage\n";
            Debug.LogWarning("[FollowClip] " + ex.GetBaseException().Message);
        }

        public void Tick(bool ready)
        {
#if UNITY_ANDROID && DEVELOPMENT_BUILD && !UNITY_EDITOR
            float now = Time.realtimeSinceStartup;
            if (session != null)
            {
                if (!ready || session.Due(now)) Stop(ready ? "limit" : "interrupted");
                if (session.Writer.IsCompleted)
                {
                    if (session.Writer.IsFaulted) { Stop("error"); Error(session.Writer.Exception); }
                    else
                    {
                        statusUntil = now + 4;
                        status = $"Saved {session.Count} pairs  drop {session.Dropped}\n";
                        Debug.Log($"[FollowClip] saved pairs={session.Count} dropped={session.Dropped} {session.DirectoryPath}");
                    }
                    session = null;
                }
            }
            if (!ready || !InputDevices.GetDeviceAtXRNode(XRNode.RightHand)
                .TryGetFeatureValue(CommonUsages.secondaryButton, out bool down) || !down)
            {
                pressedAt = -1;
                latched = false;
                return;
            }
            if (latched) return;
            if (pressedAt < 0) pressedAt = now;
            if (now - pressedAt < 1.25f) return;
            latched = true;
            if (session != null) Stop("button");
            else
            {
                try { Start(); }
                catch (Exception ex) { Error(ex); }
            }
#endif
        }
    }
}
