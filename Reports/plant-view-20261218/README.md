# 盆栽主相机 · 选中后让出预览

来源 mr/jc 9061a2ffcba5842147bc1039299379c1d7959d50。2026-12-18 08:08 +08。沿用 android-flow-20261218 的 1858 项输入，只更换 ParkSharedInterface.cs，并在六项额外 Editor 测试文件中更新 CalibratedRoomMagicChainChecks.cs。上一版 APK 不包含本次改动。

[说话](main-plant-2.png) · [生长](main-plant-3.png) · [复位](main-plant-4.png) · [点云成球](main-flower-3.png) · [交互记录](trace.txt)

保存的 BridgeStereoFusion → ParkPlant，原 JPEG 发送与 TCP 接收。BridgePlantLivePicf 通过本机 CPU YOLOv8n 重复处理同一组公开双目图，图像哈希见 [原始输入记录](../bridge-live-plant-20261123-v2/verification.json)。使用合成头姿、手势、标定和语音。每次 110 条实时回包含一次冷启动，逐条核对帧号、时间戳递增、场景、640×480、两盆植物实例与权重。非独立测试集，非头显采集。

- v1 旧测试相机外参把目标放在主相机后面。v2 使用 StereoIntegrationChecks 的光轴转换，右盆栽在视口 (0.652,0.499)，深度约 2.203 米。预览仍覆盖动画。1024 平方图中 [365,835) × [262,615) 区域十帧均有 165910 个 alpha 大于 30 的像素。
- v3 仅真实跟踪目标选中时隐藏预览，保留识别与按钮，失跟后仍新鲜的预览恢复。十帧同一区域计数降到 13435–16060。已看说话、生长、成球主视角。默认与点云花两套 A/B/C/D 各触发一次，指尖拨动 315/2048 点且停手恢复。取景有采样间隔，不能推断设备帧率。约 2.2 米处嘴部较小，仍需优化。
- BridgeRoomChain 用相同输入及录制 PICF 回归，四效果、失跟与恢复通过。未做新 Android 包、PICO 或真人手势验收。

## SHA256

- Assets/Scripts/Perception/ParkSharedInterface.cs  c59a8016b96d9e1e6fdbcfba58983161860165ac65dd400cbac6dfe52cd6a851
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  f5d8775ff3b3e044a4358d7fcbd333bda8e75fe38c8c451a5be96161fdbbd36f
- Reports/plant-view-20261218/checks.json  77994e511fd301a8d2d2e16ee004c1b856b0b6f876bac9df10807818f2b0b4ca
- Reports/plant-view-20261218/trace.txt  412a80c2ff51d3aadab132b4501157397af7a3a0bdc2cd4089d18a4223b7ac02
- Reports/plant-view-20261218/main-plant-0.png  8de22e6142ec26ddb67bd090f6dd4d023ad3e9701a0fb8502be9e5eff3817c74
- Reports/plant-view-20261218/main-plant-1.png  1cde1556f190eec2c64ea5a601fe6311aa1ff0004bdddfc2a2c4e2e80ff11d30
- Reports/plant-view-20261218/main-plant-2.png  73d8c52d5a2e7b6a4590ca5dd6fb32cfa6e747fd77d112b7b64dac70c1cfc284
- Reports/plant-view-20261218/main-plant-3.png  177ce2e71092186960e4ba65793acda7be969f2ea68ea6a2f0c39f199af40225
- Reports/plant-view-20261218/main-plant-4.png  4835df08752d3d4956a1a970f122bfde3549050f9e077166f21bf1761698ca4c
- Reports/plant-view-20261218/main-flower-0.png  df8e0cb4a9dbaf0afb331e62d7271fea4092efdd0906fd400d6a502c2ad1d6e6
- Reports/plant-view-20261218/main-flower-1.png  f2586cd5c2a38b443a32d1bd1ef3b7f1edb14542af55285b702a9c52bef9e72a
- Reports/plant-view-20261218/main-flower-2.png  8ce6379acf4a685e063a78e7f78b6241f881e3b87911eff95287bea051093502
- Reports/plant-view-20261218/main-flower-3.png  5e3760513d0660481ff0c7ccf32c62c321371d5af9551cabd7fd0605e1e89729
- Reports/plant-view-20261218/main-flower-4.png  9d4addc3cf0058f22cabda7c5f1d19e502cc22d632fb5ea5932ef2fa2859d0ec
