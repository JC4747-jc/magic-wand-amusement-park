# 粒子花的分层聚散

2026-12-18 08:15 +08，来源 mr/jc f06269a00024c594a4fe17ea26f6dd386f929f11。D 沿用 0.9 秒时长，按粒子分别控制径向位移、旋转和上升，外层金色亮点随聚拢淡出。保留 2048 点和单材质。Editor 读取粒子系统，检查聚合后每一点与对应局部球面坐标的距离均小于 0.0001。

[球形](main-flower-3.png) → [散开](scatter.png) → [回收](return.png) → [聚合](main-flower-4.png)。1024 方图，视场角 60°，深度 2.203 米。主相机区域 x∈[550,792)、y∈[215,398) 中 RGB 最大通道超过 65 的像素横向跨度为 93、210、166、87。呼吸和转动保持开启。已看散开、回收和聚合帧。

采用 android-flow-20261218 清单及预览 UI、盆栽表情、粒子花覆盖，1858 生产输入和 6 Editor 输入逐项核对，运行后核实原文件恢复。BridgeStereoFusion → ParkPlant，PC 同一公开双目图反复发送，在线 CPU YOLO 110 回包均有两个稳定实例。合成头手，两组四效、指尖扰动、失跟和预览恢复通过。最低采样可用内存 4.33 GiB。覆盖球形聚散，其他造型、真实泛化、Android 更新和 PICO 待验。

## SHA256

- Assets/Scripts/MagicMR/PointFlowerMorph.cs  9f25676cf894e62f1caeb40d29ba1b995babd823de9cf742f585b23cbbb1abb2
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  35343805fda086f605a4ee6be100ee6cb8f877d4c5da65740ee8469240cff864
- Reports/flower-flow-20261218/main-flower-3.png  f3e420479520a84278b809eb6b0d542807b06657be76d8b360f2d4203483b2fb
- Reports/flower-flow-20261218/scatter.png  58758f5dd747e7b2647a84c94744c649a0ab7dc39cf83ece7b0419bd5cf76e6f
- Reports/flower-flow-20261218/return.png  c469c86579e94a9bc6e4e583d3e3160117cf4f23409a01a84f83d2046f06da03
- Reports/flower-flow-20261218/main-flower-4.png  7f743b094a7300898285e513f04fa46b1fa769c146dce9d92b61cf6bcb6ad9fb
- Reports/flower-flow-20261218/trace.txt  75b2e6867b35de93507db58f19df27320bd1565087dfe7aeef962266de54f164
- Reports/flower-flow-20261218/checks.json  b7b4d4f5548a69235cbd0381cc658b263f489af98b173e84eb26bcf34d37beb7
