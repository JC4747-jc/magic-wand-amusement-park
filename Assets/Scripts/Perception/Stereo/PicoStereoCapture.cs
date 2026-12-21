using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Android;
using UnityEngine.UI;
using UnityEngine.XR.Management;
using Unity.XR.PXR;
using Debug = UnityEngine.Debug;

public sealed class PicoStereoCapture : MonoBehaviour
{
    const int Width = 640;
    const int Height = 480;
    const int PollDelayMs = 55;
    const int ReplyPayloadLimit = 64 * 1024;

    struct FrameCopy
    {
        public long captureTime;
        public byte[] rgba;
    }

    // One window per capture session. A delayed eye can match the previous
    // exposure even when a newer exposure arrives in the same poll.
    sealed class PairWindow
    {
        const long MaxSkewNs = 5_000_000;
        readonly FrameCopy[] left = new FrameCopy[2], right = new FrameCopy[2];

        static void Push(FrameCopy[] eyes, FrameCopy frame)
        {
            if (frame.captureTime <= 0) return;
            eyes[1] = eyes[0];
            eyes[0] = frame;
        }

        static void DiscardThrough(FrameCopy[] eyes, long time)
        {
            for (int i = 0; i < eyes.Length; i++)
                if (eyes[i].captureTime <= time) eyes[i] = default;
        }

        public bool Match(FrameCopy l, FrameCopy r, out FrameCopy a, out FrameCopy b)
        {
            Push(left, l);
            Push(right, r);
            a = b = default;
            foreach (var x in left)
            {
                if (x.captureTime == 0) continue;
                long best = MaxSkewNs + 1;
                foreach (var y in right)
                {
                    if (y.captureTime == 0) continue;
                    long skew = Math.Abs(x.captureTime - y.captureTime);
                    if (skew >= best) continue;
                    best = skew;
                    a = x;
                    b = y;
                }
                if (best > MaxSkewNs) continue;
                DiscardThrough(left, a.captureTime);
                DiscardThrough(right, b.captureTime);
                return true;
            }
            return false;
        }
    }

    // Failed acquisitions leave a default FrameCopy. Advance the SDK cursors
    // independently, never roll them back when selecting an older exposure.
    static bool SelectPair(PairWindow window, ref long lastL, ref long lastR, ref FrameCopy l, ref FrameCopy r)
    {
        bool freshL = l.captureTime > lastL, freshR = r.captureTime > lastR;
        if (!freshL && !freshR) return false;
        if (freshL) lastL = l.captureTime;
        if (freshR) lastR = r.captureTime;
        if (window == null)
            return freshL && freshR && Math.Abs(l.captureTime - r.captureTime) <= 5_000_000;
        if (!window.Match(freshL ? l : default, freshR ? r : default, out var a, out var b)) return false;
        l = a;
        r = b;
        return true;
    }

    public Perception.StereoYoloLocator locator;
    public Perception.F2GPoseClient poseClient;
    public Perception.ParkStereoReceiver parkReceiver;
    public bool recordStereo;
    [Range(0,60)] public int maxRecordPairs=60;
    int RecordingPairLimit=>Mathf.Clamp(maxRecordPairs,0,60);
    int recordedPairs;
    public static PicoStereoCapture Active { get; private set; }
    void Awake() { Active=this; }
    [Serializable] sealed class ReplayPose
    {
        public long frame_id,capture_ns,sent_timestamp_ms;
        public int scene_id;
        public Pose head,camera;
    }
    ReplayPair pendingRecord;
    byte[] pendingLeftGray,pendingRightGray,pendingLeftRgba;
    long lastRecordedFrame=-1;
    long pendingReplyCaptureNs;
    MagicMR.ParkHandEvidence parkHandEvidence;
    public void RecordAcceptedPose(long frameId,long ns,Pose head,Pose camera,long sentTimestampMs,byte sceneId) {
        if(!recordStereo || recordDirectory==null || pendingRecord==null || pendingRecord.left_ns!=ns ||
            recordedPairs>=RecordingPairLimit || Time.unscaledTime<nextRecord || frameId==lastRecordedFrame)return;
        try {
            string stem=ns.ToString(invariant);
            pendingRecord.left=stem+"-left.gray";pendingRecord.right=stem+"-right.gray";pendingRecord.left_rgba=stem+"-left.rgba";
            File.WriteAllBytes(Path.Combine(recordDirectory,pendingRecord.left),pendingLeftGray);
            File.WriteAllBytes(Path.Combine(recordDirectory,pendingRecord.right),pendingRightGray);
            File.WriteAllBytes(Path.Combine(recordDirectory,pendingRecord.left_rgba),pendingLeftRgba);
            File.AppendAllText(Path.Combine(recordDirectory,"pairs.jsonl"),JsonUtility.ToJson(pendingRecord)+"\n");
            var replayPose = new ReplayPose { frame_id=frameId,capture_ns=ns,head=head,camera=camera,
                sent_timestamp_ms=sentTimestampMs,scene_id=sceneId };
            File.AppendAllText(Path.Combine(recordDirectory,"poses.jsonl"),JsonUtility.ToJson(replayPose)+"\n");
            recordedPairs++;lastRecordedFrame=frameId;nextRecord=Time.unscaledTime+1;
            pendingReplyCaptureNs=ns;
        } catch(Exception error) {
            recordStereo=false;
            Debug.LogError("[StereoReplay] RECORDING_FAILED: "+error.Message+"; camera processing continues, incomplete journal must be rejected");
        }
    }
    public void RecordAcceptedReply(long frameId, string json)
    {
        if(!recordStereo || recordDirectory==null || pendingReplyCaptureNs==0 || frameId!=lastRecordedFrame)
            return;
        long captureNs=pendingReplyCaptureNs;
        pendingReplyCaptureNs=0;
        if(string.IsNullOrWhiteSpace(json) || Encoding.UTF8.GetByteCount(json)>ReplyPayloadLimit)
        {
            Debug.LogWarning("[StereoReplay] matched reply omitted from recording: payload empty or over 64 KiB");
            return;
        }
        try
        {
            string destination=Path.Combine(recordDirectory,captureNs.ToString(invariant)+"-reply.json");
            byte[] bytes=Encoding.UTF8.GetBytes(json);
            using(var stream=new FileStream(destination,FileMode.CreateNew,FileAccess.Write))
                stream.Write(bytes,0,bytes.Length);
            parkHandEvidence?.NoteRecordedReply(frameId,captureNs,Time.unscaledTime);
        }
        catch(Exception error)
        {
            recordStereo=false;
            Debug.LogError("[StereoReplay] REPLY_RECORDING_FAILED: "+error.Message+"; camera processing continues");
        }
    }
    float nextRecord;
    string recordDirectory;
    [Serializable] sealed class ReplayPair {
        public long left_ns,right_ns;
        public int width=Width,height=Height;
        public Vector4 intrinsics;
        public Pose cameraPose;
        public float baseline;
        public string left,right,left_rgba;
    }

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
    long rejectedPairCount;
    long lastLeftTime;
    long lastRightTime;
    double lastTimestampDeltaMs;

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
            pendingReplyCaptureNs=0;
            recordDirectory=null;
            recordStereo |= File.Exists(Path.Combine(Application.persistentDataPath,"record-stereo.enabled"));
            if(recordStereo) { recordDirectory=Path.Combine(Application.persistentDataPath,"stereo-replay-"+id); Directory.CreateDirectory(recordDirectory); }
            journal?.Dispose();
            journal = new StreamWriter(Path.Combine(Application.persistentDataPath,
                "stereo-depth-" + id + ".log")) { AutoFlush = true };
            Trace("APP_START version=" + ("1.0 stereo YOLO") + " os=" + SystemInfo.operatingSystem +
                  " device=" + SystemInfo.deviceModel);

            await WaitForXr();
            await RequireCameraPermission();
            ValidateCameraCapabilities();
            await CreateStereoCameras();
            ReadCalibration();
            if (stopping) return;
            PXR_Manager.EnableVideoSeeThrough = true;

            Require(PXR_CameraImage.BeginCameraCapture(Left), "Begin left capture");
            leftCapturing = true;
            Require(PXR_CameraImage.BeginCameraCapture(Right), "Begin right capture");
            rightCapturing = true;
            if(parkReceiver)
                parkHandEvidence=MagicMR.ParkHandEvidence.TryOpen(recordDirectory,Application.persistentDataPath,Time.unscaledTime);
            phase = "SEARCHING_DEPTH";
            detail = "Aim the yellow crosshair at a textured object 0.4-3 m away.";
            Trace("CAPTURE_BEGIN center=" + Math.Round(leftK.principalPoint.X) + "," +
                  Math.Round(leftK.principalPoint.Y));

            PairWindow pairs = null;
            while (!stopping)
            {
                await Task.Delay(PollDelayMs);
                if (stopping) break;
                PxrResult leftResult = TryAcquire(Left, lastLeftTime, out FrameCopy leftFrame);
                PxrResult rightResult = TryAcquire(Right, lastRightTime, out FrameCopy rightFrame);
                bool park = parkReceiver != null && parkReceiver.isActiveAndEnabled;
                if (!park) pairs = null;
                else if (pairs == null) pairs = new PairWindow();
                if (!SelectPair(pairs, ref lastLeftTime, ref lastRightTime, ref leftFrame, ref rightFrame))
                {
                    if (leftResult == PxrResult.SUCCESS && rightResult == PxrResult.SUCCESS &&
                        Math.Abs((double)leftFrame.captureTime - rightFrame.captureTime) > 5_000_000)
                    {
                        rejectedPairCount++;
                        phase = "PAIR_NOT_SYNCHRONIZED";
                        detail = "Waiting for a synchronized left/right pair.";
                        locator?.Invalidate("PAIR_OUT_OF_SYNC");
                    }
                    continue;
                }
                lastTimestampDeltaMs = Math.Abs((double)leftFrame.captureTime - rightFrame.captureTime) / 1_000_000.0;
                pairCount++;
                byte[] leftGray=ToGray(leftFrame.rgba),rightGray=ToGray(rightFrame.rgba);
                // Recording cadence is evaluated only after a successful PICF send.
                // AcceptPair synchronously reports the exact sent capture timestamp.
                if(recordStereo && recordedPairs<RecordingPairLimit) {
                    pendingRecord=new ReplayPair {left_ns=leftFrame.captureTime,right_ns=rightFrame.captureTime,baseline=baselineMeters,
                        intrinsics=new Vector4(leftK.focalLength.X,leftK.focalLength.Y,leftK.principalPoint.X,leftK.principalPoint.Y),
                        cameraPose=new Pose(new Vector3(leftE.pose.Position.X,leftE.pose.Position.Y,leftE.pose.Position.Z),new Quaternion(leftE.pose.Orientation.X,leftE.pose.Orientation.Y,leftE.pose.Orientation.Z,leftE.pose.Orientation.W))};
                    pendingLeftGray=leftGray;pendingRightGray=rightGray;pendingLeftRgba=leftFrame.rgba;
                }
                try {
                    if (parkReceiver != null && parkReceiver.isActiveAndEnabled)
                        parkReceiver.AcceptPair(leftFrame.rgba,leftGray,rightGray, leftK, leftE, baselineMeters, leftFrame.captureTime);
                    else
                        locator?.AcceptPair(leftFrame.rgba,leftGray,rightGray, leftK, leftE, baselineMeters, leftFrame.captureTime, rightFrame.captureTime);
                    poseClient?.OfferPair(leftFrame.rgba,rightGray,leftK,rightK,leftE,rightE,
                        leftFrame.captureTime,rightFrame.captureTime);
                } finally {
                    pendingRecord=null;pendingLeftGray=null;pendingRightGray=null;pendingLeftRgba=null;
                }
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
            parkHandEvidence?.Dispose();
            parkHandEvidence=null;
            StopAndDestroyCameras();
            running = false;
        }
    }

    async void OnApplicationPause(bool paused)
    {
        if (paused)
        {
            parkHandEvidence?.Dispose();
            parkHandEvidence=null;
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

    void ValidateCameraCapabilities()
    {
        phase = "CHECKING_STEREO_CAMERAS";
        Require(PXR_CameraImage.GetAvailableCameras(out XrCameraIdPICO[] cameras), "GetAvailableCameras");
        cameras ??= Array.Empty<XrCameraIdPICO>();
        if (!cameras.Contains(Left) || !cameras.Contains(Right))
            throw new NotSupportedException("RGB_LEFT and RGB_RIGHT are required");
        ValidateCapabilities(Left);
        ValidateCapabilities(Right);
        Trace("CAMERAS_OK values=" + string.Join(",", cameras.Select(CameraName)) +
              " config=640x480@30/RGBA8888/RAW/PINHOLE");
    }

    void ValidateCapabilities(XrCameraIdPICO id)
    {
        Require(PXR_CameraImage.GetCameraImageResolutionCapability(id, out PxrExtent2Di[] resolutions), CameraName(id) + " resolutions");
        Require(PXR_CameraImage.GetCameraImageFpsCapability(id, out XrCameraImageFpsPICO[] fps), CameraName(id) + " fps");
        Require(PXR_CameraImage.GetCameraImageFormatCapability(id, out XrCameraImageFormatPICO[] formats), CameraName(id) + " formats");
        Require(PXR_CameraImage.GetCameraDataTransferTypeCapability(id, out XrCameraDataTransferTypePICO[] transfers), CameraName(id) + " transfers");
        Require(PXR_CameraImage.GetCameraCameraModelCapability(id, out XrCameraModelPICO[] models), CameraName(id) + " models");
        if (!resolutions.Any(r => r.width == Width && r.height == Height) ||
            !fps.Contains(XrCameraImageFpsPICO.XR_CAMERA_IMAGE_FPS_30_PICO) ||
            !formats.Contains(XrCameraImageFormatPICO.XR_CAMERA_IMAGE_FORMAT_RGBA_8888_PICO) ||
            !transfers.Contains(XrCameraDataTransferTypePICO.XR_CAMERA_DATA_TRANSFER_TYPE_RAW_BUFFER_PICO) ||
            !models.Contains(XrCameraModelPICO.XR_CAMERA_MODEL_PINHOLE_PICO))
            throw new NotSupportedException(CameraName(id) + " lacks the required stereo configuration");
    }

    async Task CreateStereoCameras()
    {
        phase = "CREATING_STEREO_SESSIONS";
        Require(await PXR_CameraImage.CreateCameraDeviceAsync(Left), "Create left device");
        leftDevice = true;
        if (stopping) throw new OperationCanceledException();
        Require(await PXR_CameraImage.CreateCameraDeviceAsync(Right), "Create right device");
        rightDevice = true;
        if (stopping) throw new OperationCanceledException();
        Require(await PXR_CameraImage.CreateCameraCaptureSessionAsync(Left, Width, Height,
                XrCameraImageFpsPICO.XR_CAMERA_IMAGE_FPS_30_PICO,
                XrCameraImageFormatPICO.XR_CAMERA_IMAGE_FORMAT_RGBA_8888_PICO,
                XrCameraDataTransferTypePICO.XR_CAMERA_DATA_TRANSFER_TYPE_RAW_BUFFER_PICO,
                XrCameraModelPICO.XR_CAMERA_MODEL_PINHOLE_PICO), "Create left session");
        leftSession = true;
        if (stopping) throw new OperationCanceledException();
        Require(await PXR_CameraImage.CreateCameraCaptureSessionAsync(Right, Width, Height,
                XrCameraImageFpsPICO.XR_CAMERA_IMAGE_FPS_30_PICO,
                XrCameraImageFormatPICO.XR_CAMERA_IMAGE_FORMAT_RGBA_8888_PICO,
                XrCameraDataTransferTypePICO.XR_CAMERA_DATA_TRANSFER_TYPE_RAW_BUFFER_PICO,
                XrCameraModelPICO.XR_CAMERA_MODEL_PINHOLE_PICO), "Create right session");
        rightSession = true;
        if (stopping) throw new OperationCanceledException();
    }

    [Serializable] sealed class CalibrationSnapshot
    {
        public string captured_utc, device_model, device_id, operating_system;
        public string parameter_source="PXR_CameraImage device calibration";
        public string units="focal/principal: pixels; camera translation/baseline: meters";
        public string camera_pose_frame="SDK camera pose relative to XR device; optical conversion applied separately";
        public string distortion_status="UNKNOWN: SDK XrCameraIntrinsics exposes no distortion coefficients";
        public string rectification_status="UNVERIFIED: PINHOLE session requested; epipolar residual measurement required";
        public int width=Width,height=Height;
        public Vector4 left_intrinsics,right_intrinsics;
        public Vector2 left_fov_degrees,right_fov_degrees;
        public Pose left_camera_to_headset,right_camera_to_headset;
        public float baseline_m;
    }

    static Pose CalibrationPose(XrCameraExtrinsics extrinsics)
    {
        var p=extrinsics.pose.Position;var q=extrinsics.pose.Orientation;
        return new Pose(new Vector3(p.X,p.Y,p.Z),new Quaternion(q.X,q.Y,q.Z,q.W));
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
        var snapshot=new CalibrationSnapshot {
            captured_utc=DateTime.UtcNow.ToString("O",invariant),
            device_model=SystemInfo.deviceModel,device_id=SystemInfo.deviceUniqueIdentifier,
            operating_system=SystemInfo.operatingSystem,
            left_intrinsics=new Vector4(leftK.focalLength.X,leftK.focalLength.Y,leftK.principalPoint.X,leftK.principalPoint.Y),
            right_intrinsics=new Vector4(rightK.focalLength.X,rightK.focalLength.Y,rightK.principalPoint.X,rightK.principalPoint.Y),
            left_fov_degrees=new Vector2(leftK.fov.X,leftK.fov.Y),right_fov_degrees=new Vector2(rightK.fov.X,rightK.fov.Y),
            left_camera_to_headset=CalibrationPose(leftE),right_camera_to_headset=CalibrationPose(rightE),
            baseline_m=baselineMeters
        };
        try {
            string calibrationPath=Path.Combine(recordDirectory??Application.persistentDataPath,"device-calibration.json");
            File.WriteAllText(calibrationPath,JsonUtility.ToJson(snapshot,true));
            Trace("CALIBRATION_SNAPSHOT "+calibrationPath+" distortion=UNKNOWN rectification=UNVERIFIED");
        } catch(Exception error) {
            Debug.LogWarning("[StereoCapture] Calibration snapshot save failed: "+error.Message);
        }
    }

    PxrResult TryAcquire(XrCameraIdPICO id, long lastTime, out FrameCopy frame)
    {
        frame = default;
        PxrResult result = PXR_CameraImage.AcquireCameraImage(id, lastTime, out ulong imageId, out long captureTime);
        if (result != PxrResult.SUCCESS) return result;
        try
        {
            Require(PXR_CameraImage.GetCameraImageData(id, imageId, out XrCameraImageDataRawBuffer raw), CameraName(id) + " image data");
            if (raw.width != Width || raw.height != Height || raw.buffer == IntPtr.Zero || raw.bufferSize == 0)
                throw new InvalidDataException(CameraName(id) + " returned an invalid raw frame");
            byte[] bytes = new byte[(int)raw.bufferSize];
            Marshal.Copy(raw.buffer, bytes, 0, bytes.Length);
            frame.captureTime = captureTime;
            frame.rgba = RepackRows(bytes, (int)raw.stride);
            return result;
        }
        finally
        {
            PXR_CameraImage.ReleaseCameraImage(id, imageId);
        }
    }

    static byte[] RepackRows(byte[] source, int stride)
    {
        int rowBytes = Width * 4;
        int expected = rowBytes * Height;
        if (stride == rowBytes && source.Length == expected) return source;
        if (stride < rowBytes || source.Length < stride * Height)
            throw new InvalidDataException("Unexpected RGBA stride " + stride);
        var packed = new byte[expected];
        for (int row = 0; row < Height; row++)
            Buffer.BlockCopy(source, row * stride, packed, row * rowBytes, rowBytes);
        return packed;
    }

    static byte[] ToGray(byte[] rgba)
    {
        var gray = new byte[Width * Height];
        for (int pixel = 0, source = 0; pixel < gray.Length; pixel++, source += 4)
            gray[pixel] = (byte)((77 * rgba[source] + 150 * rgba[source + 1] + 29 * rgba[source + 2]) >> 8);
        return gray;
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
        if(Active==this)Active=null;
        destroyed = true;
        stopping = true;
        parkHandEvidence?.Dispose();
        parkHandEvidence=null;
        StopAndDestroyCameras();
        Trace("APP_DESTROY pairs=" + pairCount);
        journal?.Dispose();
        journal = null;
    }
}



