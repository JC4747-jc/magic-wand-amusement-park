# 犬类主相机回放

2026-12-18 08:23 +08，基于 mr/jc a22a0a348e90b6d447261034210d107b4b0edaed。选中已跟踪的真实宠物后暂时收起检测图，保持识别和候选菜单。仅在图像仍新鲜时失跟恢复预览。测试保留原有近景，另用零位姿主相机、60°、1024 方图和完整界面取样。

BridgeStereoFusion → ParkPet。采用 android-flow-20261218 输入和表情、粒子花、共享界面覆盖。核对 1858 项及来自上述提交的 8 项编辑器文件（含本轮修改的 Metric）。恢复原文件并复核哈希。Total-Recon 犬类 147–149 三帧循环，左右灰度、发送图和 LiDAR 来源与原 20261123 记录一致。CPU YOLOv8n 45 回包含冷启动，最低犬类置信度 0.881，目标 ID 一致。首次三帧深度与 LiDAR 差值约 0.084、0.156、0.093 米。合成手势选中和 A/B/C/D 通过，失跟隐藏、预览恢复、三帧重获和重置通过。最低采样可用内存 4.28 GiB。

已查看[描边](main-Appearance.png)、[梦境](main-Agency.png)、[消梦](main-Rule.png)、[奖励](main-Deconstruction.png)。约 2.3 米，黑底下漫画描边偏弱。截图为虚拟渲染层，未合成透视实景。未验证猫、真实手势、头部接触、泛化或新版 Android/PICO。

## SHA256

- Assets/Scripts/Perception/ParkSharedInterface.cs  cabc3a8a1fe391224c6d5941d0285e9f32bd2dcd05b984f8c5f8b48f85ba94fd
- Assets/Editor/PetLiveRecognitionMetric.cs  d1deb1154057b2bfd60cb88d494c13bf2ba265504100ac6e9365fe7829f11229
- Reports/dog-view-20261218/main-Appearance.png  9f6c5ca05668fb79fdcf304f4b202c5bceb3ec18d72976ebe4ed6a81a661bb3c
- Reports/dog-view-20261218/main-Agency.png  b2648b96c76c055d4af08ff9439b2af2cbfdb087f04c268387082e0befb72281
- Reports/dog-view-20261218/main-Rule.png  d6a6d66374d88753e042c85b0ca7d319c8d641755e36b61323748a2da8905e52
- Reports/dog-view-20261218/main-Deconstruction.png  9068614a9e7a8c2ec57af217480fc9cc1a4b4a93182162090eebfdab0ed1c400
- Reports/dog-view-20261218/trace.txt  b8c69e98848295ca62bf1dda86935aad25f42f604687ca2e8ee177e9e56a4e13
- Reports/dog-view-20261218/checks.json  fa8ceaf6a3eb6d3ee923759b54db1def64b95838546afde20bbc6b7e7e50b2e2
