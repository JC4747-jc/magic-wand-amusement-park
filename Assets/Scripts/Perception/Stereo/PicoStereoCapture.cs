using System;
using Unity.Profiling;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Android;
using UnityEngine.UI;
using UnityEngine.XR.Management;
using Unity.XR.PXR;
using Debug = UnityEngine.Debug;

public sealed class PicoStereoCapture : MonoBehaviour
{
    const int Width = StereoPairBuffer.Width;
    const int Height = StereoPairBuffer.Height;
    const XrCameraImageFpsPICO Fps30 = XrCameraImageFpsPICO.XR_CAMERA_IMAGE_FPS_30_PICO;
    const XrCameraImageFpsPICO Fps60 = XrCameraImageFpsPICO.XR_CAMERA_IMAGE_FPS_60_PICO;
    static readonly ProfilerMarker AcquireMarker = new ProfilerMarker("Lighter.AcquireStereo");
    static readonly ProfilerMarker ConvertMarker = new ProfilerMarker("Lighter.ConvertStereo");

    sealed class GrayPair
    {
        public readonly byte[] left = new byte[Width * Height], right = new byte[Width * Height];
    }
    readonly StereoPairBuffer pairs = new StereoPairBuffer();
    // Two in-flight requests, the currently dispatched reply, and one spare
    // for capture (also used by the optional independent pose stream).
    readonly GrayPair[] grayPool = new GrayPair[Perception.StereoRequestBuffer.Capacity + 2];
    GrayPair AvailablePair()
    {
        for (int i = 0; i < grayPool.Length; i++)
        {
            var pair = grayPool[i] ??= new GrayPair();
            if (locator == null || !locator.RetainsGray(pair.left)) return pair;
        }
        throw new InvalidOperationException("All stereo gray pairs are pinned");
    }
    byte[] colour;

    public Perception.StereoYoloLocator locator;
    public Perception.F2GPoseClient poseClient;

    // Optional synchronous readers. Camera buffers are borrowed for this call only.
    public delegate void PairReader(StereoPairBuffer.Eye left, StereoPairBuffer.Eye right,
        XrCameraIntrinsics leftLens, XrCameraExtrinsics leftPose,
        XrCameraIntrinsics rightLens, XrCameraExtrinsics rightPose);
    public PairReader ReadPair { get; set; }

    static readonly XrCameraIdPICO Left = XrCameraIdPICO.XR_CAMERA_ID_RGB_LEFT_PICO;
    static readonly XrCameraIdPICO Right = XrCameraIdPICO.XR_CAMERA_ID_RGB_RIGHT_PICO;
    readonly CultureInfo invariant = CultureInfo.InvariantCulture;

    StreamWriter journal;
    XrCameraIntrinsics leftK;
    XrCameraExtrinsics leftE;
    XrCameraIntrinsics rightK;
    XrCameraExtrinsics rightE;
    float baselineMeters;
    string phase = "STARTING";
    string detail = "Waiting for PICO XR.";
    bool leftDevice;
    bool rightDevice;
    bool leftSession;
    bool rightSession;
    bool leftCapturing;
    bool rightCapturing;
    bool stopping;
    bool running, destroyed;
    long pairCount;
    long lastLeftTime;
    long lastRightTime;

    async void Start()
    {
        if (running || destroyed) return;
        running = true;
        stopping = false;
        try
        {
            if (Application.isEditor)
            {
                phase = "DEVICE_REQUIRED";
                detail = "Run this APK on PICO 4 Ultra.";
                return;
            }

            string id = DateTime.UtcNow.ToString("yyyyMMdd-HHmmss", invariant);
            journal?.Dispose();
            journal = new StreamWriter(Path.Combine(Application.persistentDataPath,
                "stereo-depth-" + id + ".log")) { AutoFlush = true };
            Trace("APP_START version=" + Application.version + " os=" + SystemInfo.operatingSystem +
                  " device=" + SystemInfo.deviceModel);

            await WaitForXr();
            await RequireCameraPermission();
            float sendTarget = locator != null && locator.sender != null ? locator.sender.MaxSendFps : 0;
            var rate = ValidateCameraCapabilities(sendTarget, out bool canUse30);
            try
            {
                await StartStereoCameras(rate);
            }
            catch (InvalidOperationException e) when (rate == Fps60 && canUse30 && !stopping)
            {
                // Separate SDK capability lists do not guarantee this combination on both eyes.
                Trace("CAMERA_FALLBACK from=60 to=30 reason=" + e.Message);
                StopAndDestroyCameras();
                rate = Fps30;
                await StartStereoCameras(rate);
            }
            if (stopping) return;
            int cameraHz = rate == Fps60 ? 60 : 30;
            if (locator != null) locator.CameraConfigHz = cameraHz;
            Trace($"CAMERAS_OK config={Width}x{Height}@{cameraHz}/RGBA8888/RAW/PINHOLE sendTargetHz={sendTarget}");
            phase = "SEARCHING_DEPTH";
            detail = "Aim the yellow crosshair at a textured object 0.4-3 m away.";
            Trace("CAPTURE_BEGIN rows=top_down_from_bottom_up_raw center=" + Math.Round(leftK.principalPoint.X) + "," +
                  Math.Round(leftK.principalPoint.Y));

            pairs.Consume(long.MaxValue, long.MaxValue);
            // At 60 Hz let the sender's fractional deadline pace acquisition.
            // A fixed 25 ms wait would skip every other exposure at 90 Hz Unity updates.
            float pollInterval = sendTarget > 30 ? 0f : .025f;
            float nextPoll = 0;
            int previousUnmatched = pairs.Unmatched;
            float reportAt = Time.unscaledTime + 5f;
            long previousPairs = pairCount;
            while (!stopping)
            {
                // Wake on Unity's next tick, without adding a full polling interval
                // after each completed JPEG. Gate expensive SDK copies before capture.
                await Task.Yield();
                if (stopping) break;
                float now = Time.unscaledTime;
                if (now >= reportAt)
                {
                    float elapsed = now - reportAt + 5f;
                    Debug.Log($"[StereoRate] pairs={pairCount-previousPairs} unmatchedEyes={pairs.Unmatched-previousUnmatched} seconds={elapsed:F2} " +
                        $"pairHz={(pairCount-previousPairs)/elapsed:F1} cameraConfigHz={cameraHz} sendTargetHz={sendTarget}");
                    previousPairs = pairCount;
                    previousUnmatched = pairs.Unmatched;
                    reportAt = now + 5f;
                }
                if (now < nextPoll) continue;
                if ((locator == null || (!locator.CanRequestFrame && !locator.IsHeld && !locator.NeedsPreviewPair)) &&
                    (poseClient == null || !poseClient.CanOfferPair)) continue;
                using (AcquireMarker.Auto())
                {
                    TryAcquire(Left, ref lastLeftTime);
                    TryAcquire(Right, ref lastRightTime);
                }
                if (!pairs.TryPeek(out var a, out var b)) continue;
                nextPoll = now + pollInterval;
                long leftTime = a.timestamp, rightTime = b.timestamp;
                var gray = AvailablePair();
                bool direct = locator != null && locator.pipelineStereo && poseClient == null;
                if (!direct) colour ??= new byte[Width * Height * 4];
                using (ConvertMarker.Auto())
                {
                    a.Convert(gray.left, direct ? null : colour);
                    b.Convert(gray.right);
                }
                if (ReadPair != null)
                {
                    try { ReadPair(a,b,leftK,leftE,rightK,rightE); }
                    catch (Exception ex) { Debug.LogException(ex); ReadPair = null; }
                }
                pairs.Consume(leftTime, rightTime);
                pairCount++;
                locator?.AcceptPair(colour, gray.left, gray.right, leftK, leftE, baselineMeters, leftTime, rightTime,
                    direct ? a : null);
                poseClient?.OfferPair(colour, gray.right, leftK, rightK, leftE, rightE, leftTime, rightTime);
            }
        }
        catch (Exception e)
        {
            phase = "STOPPED";
            detail = e.GetType().Name + ": " + e.Message;
            Trace("ERROR " + detail);
            locator?.Invalidate("STOPPED: " + detail);
            Debug.LogException(e);
        }
        finally
        {
            StopAndDestroyCameras();
            running = false;
        }
    }

    async void OnApplicationPause(bool paused)
    {
        if (paused)
        {
            // Permission dialogs before capture must not cancel camera setup.
            if (leftCapturing || rightCapturing) stopping = true;
            locator?.Invalidate("PAUSED");
        }
        else if (stopping)
        {
            while (running && !destroyed) await Task.Delay(100);
            if (!destroyed) { lastLeftTime = lastRightTime = 0; Start(); }
        }
    }

    async Task WaitForXr()
    {
        float deadline = Time.realtimeSinceStartup + 30f;
        while (XRGeneralSettings.Instance?.Manager?.activeLoader == null ||
               !XRGeneralSettings.Instance.Manager.isInitializationComplete)
        {
            if (Time.realtimeSinceStartup > deadline) throw new TimeoutException("PICO XR loader initialization");
            if (stopping) throw new OperationCanceledException();
            await Task.Delay(100);
        }
        Trace("XR_READY loader=" + XRGeneralSettings.Instance.Manager.activeLoader.name);
    }

    async Task RequireCameraPermission()
    {
        if (Permission.HasUserAuthorizedPermission(Permission.Camera))
        {
            Trace("PERMISSION_OK " + Permission.Camera);
            return;
        }
        phase = "CAMERA_PERMISSION_REQUIRED";
        detail = "Allow Camera in the system dialog.";
        var completion = new TaskCompletionSource<bool>();
        var callbacks = new PermissionCallbacks();
        callbacks.PermissionGranted += _ => completion.TrySetResult(true);
        callbacks.PermissionDenied += _ => completion.TrySetResult(false);
        Permission.RequestUserPermission(Permission.Camera, callbacks);
        float deadline = Time.realtimeSinceStartup + 120f;
        while (!completion.Task.IsCompleted && !Permission.HasUserAuthorizedPermission(Permission.Camera))
        {
            if (Time.realtimeSinceStartup > deadline) throw new TimeoutException("Camera permission");
            if (stopping) throw new OperationCanceledException();
            await Task.Delay(100);
        }
        if (!Permission.HasUserAuthorizedPermission(Permission.Camera))
            throw new UnauthorizedAccessException("Camera permission was denied");
        Trace("PERMISSION_GRANTED " + Permission.Camera);
    }

    XrCameraImageFpsPICO ValidateCameraCapabilities(float sendTarget, out bool canUse30)
    {
        phase = "CHECKING_STEREO_CAMERAS";
        Require(PXR_CameraImage.GetAvailableCameras(out XrCameraIdPICO[] cameras), "GetAvailableCameras");
        cameras ??= Array.Empty<XrCameraIdPICO>();
        if (!cameras.Contains(Left) || !cameras.Contains(Right))
            throw new NotSupportedException("RGB_LEFT and RGB_RIGHT are required");
        var left = ValidateCapabilities(Left);
        var right = ValidateCapabilities(Right);
        Trace($"CAMERA_RATES left={string.Join(",", left)} right={string.Join(",", right)} sendTargetHz={sendTarget}");
        var rate = SelectStereoRate(sendTarget, left, right, out canUse30);
        if (sendTarget > 30 && rate == Fps30)
            Trace("CAMERA_FALLBACK from=60 to=30 reason=60_unavailable_on_both_eyes");
        return rate;
    }

    public static XrCameraImageFpsPICO SelectStereoRate(float sendTarget, XrCameraImageFpsPICO[] left,
        XrCameraImageFpsPICO[] right, out bool canUse30)
    {
        canUse30 = left.Contains(Fps30) && right.Contains(Fps30);
        if (sendTarget > 30 && left.Contains(Fps60) && right.Contains(Fps60)) return Fps60;
        if (canUse30) return Fps30;
        throw new NotSupportedException("No compatible stereo camera frame rate");
    }

    XrCameraImageFpsPICO[] ValidateCapabilities(XrCameraIdPICO id)
    {
        Require(PXR_CameraImage.GetCameraImageResolutionCapability(id, out PxrExtent2Di[] resolutions), CameraName(id) + " resolutions");
        Require(PXR_CameraImage.GetCameraImageFpsCapability(id, out XrCameraImageFpsPICO[] fps), CameraName(id) + " fps");
        Require(PXR_CameraImage.GetCameraImageFormatCapability(id, out XrCameraImageFormatPICO[] formats), CameraName(id) + " formats");
        Require(PXR_CameraImage.GetCameraDataTransferTypeCapability(id, out XrCameraDataTransferTypePICO[] transfers), CameraName(id) + " transfers");
        Require(PXR_CameraImage.GetCameraCameraModelCapability(id, out XrCameraModelPICO[] models), CameraName(id) + " models");
        if (!resolutions.Any(r => r.width == Width && r.height == Height) ||
            !formats.Contains(XrCameraImageFormatPICO.XR_CAMERA_IMAGE_FORMAT_RGBA_8888_PICO) ||
            !transfers.Contains(XrCameraDataTransferTypePICO.XR_CAMERA_DATA_TRANSFER_TYPE_RAW_BUFFER_PICO) ||
            !models.Contains(XrCameraModelPICO.XR_CAMERA_MODEL_PINHOLE_PICO))
            throw new NotSupportedException(CameraName(id) + " lacks the required stereo configuration");
        return fps ?? Array.Empty<XrCameraImageFpsPICO>();
    }

    async Task StartStereoCameras(XrCameraImageFpsPICO rate)
    {
        phase = "CREATING_STEREO_SESSIONS";
        Require(await PXR_CameraImage.CreateCameraDeviceAsync(Left), "Create left device");
        leftDevice = true;
        if (stopping) throw new OperationCanceledException();
        Require(await PXR_CameraImage.CreateCameraDeviceAsync(Right), "Create right device");
        rightDevice = true;
        if (stopping) throw new OperationCanceledException();
        Require(await PXR_CameraImage.CreateCameraCaptureSessionAsync(Left, Width, Height, rate,
                XrCameraImageFormatPICO.XR_CAMERA_IMAGE_FORMAT_RGBA_8888_PICO,
                XrCameraDataTransferTypePICO.XR_CAMERA_DATA_TRANSFER_TYPE_RAW_BUFFER_PICO,
                XrCameraModelPICO.XR_CAMERA_MODEL_PINHOLE_PICO), "Create left session");
        leftSession = true;
        if (stopping) throw new OperationCanceledException();
        Require(await PXR_CameraImage.CreateCameraCaptureSessionAsync(Right, Width, Height, rate,
                XrCameraImageFormatPICO.XR_CAMERA_IMAGE_FORMAT_RGBA_8888_PICO,
                XrCameraDataTransferTypePICO.XR_CAMERA_DATA_TRANSFER_TYPE_RAW_BUFFER_PICO,
                XrCameraModelPICO.XR_CAMERA_MODEL_PINHOLE_PICO), "Create right session");
        rightSession = true;
        if (stopping) throw new OperationCanceledException();
        ReadCalibration();
        PXR_Manager.EnableVideoSeeThrough = true;
        Require(PXR_CameraImage.BeginCameraCapture(Left), "Begin left capture");
        leftCapturing = true;
        Require(PXR_CameraImage.BeginCameraCapture(Right), "Begin right capture");
        rightCapturing = true;
    }

    void ReadCalibration()
    {
        phase = "READING_CALIBRATION";
        Require(PXR_CameraImage.GetCameraIntrinsics(Left, out leftK), "Get left intrinsics");
        Require(PXR_CameraImage.GetCameraExtrinsics(Left, out leftE), "Get left extrinsics");
        Require(PXR_CameraImage.GetCameraIntrinsics(Right, out rightK), "Get right intrinsics");
        Require(PXR_CameraImage.GetCameraExtrinsics(Right, out rightE), "Get right extrinsics");
        baselineMeters = Distance(leftE.pose.Position, rightE.pose.Position);
        if (leftK.focalLength.X <= 0 || leftK.focalLength.Y <= 0 || baselineMeters < 0.01f)
            throw new InvalidDataException("Invalid camera calibration");
        Trace("CALIBRATION fx=" + leftK.focalLength.X.ToString("F4", invariant) +
              " fy=" + leftK.focalLength.Y.ToString("F4", invariant) +
              " cx=" + leftK.principalPoint.X.ToString("F4", invariant) +
              " cy=" + leftK.principalPoint.Y.ToString("F4", invariant) +
              " baseline_m=" + baselineMeters.ToString("F6", invariant) +
              " left_q=" + QuaternionText(leftE.pose.Orientation) +
              " right_q=" + QuaternionText(rightE.pose.Orientation));
    }

    void TryAcquire(XrCameraIdPICO id, ref long lastTime)
    {
        if (PXR_CameraImage.AcquireCameraImage(id, lastTime, out ulong imageId, out long captureTime)
            != PxrResult.SUCCESS) return;
        try
        {
            if (captureTime <= lastTime) return;
            Require(PXR_CameraImage.GetCameraImageData(id, imageId, out XrCameraImageDataRawBuffer raw),
                id == Left ? "RGB_LEFT image data" : "RGB_RIGHT image data");
            if (raw.width != Width || raw.height != Height || raw.buffer == IntPtr.Zero || raw.bufferSize == 0)
                throw new InvalidDataException(CameraName(id) + " returned an invalid raw frame");
            var slot = pairs.Next(id == Left);
            slot.Prepare(captureTime, checked((int)raw.stride), checked((int)raw.bufferSize));
            Marshal.Copy(raw.buffer, slot.pixels, 0, slot.pixels.Length);
            lastTime = captureTime;
        }
        finally
        {
            PXR_CameraImage.ReleaseCameraImage(id, imageId);
        }
    }

    void Trace(string message)
    {
        string line = DateTime.UtcNow.ToString("O", invariant) + " " + message;
        Debug.Log("[StereoCapture] " + line);
        journal?.WriteLine(line);
    }

    static void Require(PxrResult result, string operation)
    {
        if (result != PxrResult.SUCCESS)
            throw new InvalidOperationException(operation + " returned " + result + " (" + (int)result + ")");
    }

    void StopAndDestroyCameras()
    {
        if (leftCapturing) { PXR_CameraImage.EndCameraCapture(Left); leftCapturing = false; }
        if (rightCapturing) { PXR_CameraImage.EndCameraCapture(Right); rightCapturing = false; }
        if (leftSession) { PXR_CameraImage.DestroyCameraCaptureSession(Left); leftSession = false; }
        if (rightSession) { PXR_CameraImage.DestroyCameraCaptureSession(Right); rightSession = false; }
        if (leftDevice) { PXR_CameraImage.DestroyCameraDevice(Left); leftDevice = false; }
        if (rightDevice) { PXR_CameraImage.DestroyCameraDevice(Right); rightDevice = false; }
    }

    static float Distance(XrVector3f a, XrVector3f b)
    {
        float x = a.X - b.X;
        float y = a.Y - b.Y;
        float z = a.Z - b.Z;
        return (float)Math.Sqrt(x * x + y * y + z * z);
    }

    string QuaternionText(XrQuaternionf value) => "(" + value.X.ToString("F4", invariant) + "," +
        value.Y.ToString("F4", invariant) + "," + value.Z.ToString("F4", invariant) + "," +
        value.W.ToString("F4", invariant) + ")";

    static string CameraName(XrCameraIdPICO value) => value == Left ? "RGB_LEFT" : value == Right ? "RGB_RIGHT" : ((int)value).ToString();

    void OnDestroy()
    {
        destroyed = true;
        stopping = true;
        StopAndDestroyCameras();
        Trace("APP_DESTROY pairs=" + pairCount);
        journal?.Dispose();
        journal = null;
    }
}



