# 主入口遮挡修复与 14 场景切换检查

2026-12-21。基于 mr/jc c4c26584c3e91a42588405a5960a0be4241b8894 和 android-awake-20261221 的 1858 项输入。v1 原入口白色定位文字挡住两排按钮。v2 只调整 BridgeStereoFusion 的 Stereo Debug 到右下，同步生成器，保留姿态和修复场景位置。三次进入入口时，分别检查与共享状态、菜单、检测、目标选择的相机投影矩形，12 项均未相交，面板四角在视口内。见 [原图](v1-bridge.png)、[改后](v2-bridge.png)、[投影](panels.txt)。

## 复核范围

两版各在隔离工程替换 LegacySceneStartupProbe 为对应编辑器检查。v2 用 run.ps1 -Checkout 指定既有校验工作树，-Run -Tag 指定新批次，verify.py 加批次名对照本机 v1。bounded.ps1 保留资源和时间限制。Unity Editor 同一次播放按 Single 从保存场景加载，14 个场景两遍再回入口，每次等至少 1.5 秒、12 帧。每版 29 个原相机快照、28 次卸载，累计检查 1820 个前场景对象引用，切换后均已销毁。每次只有一台活动相机。MagicMR 首次进入后常驻一个 DataLogger，符合源码；排除这个单例后，重复进入时项目组件类型和激活状态、相机清单、Park 角色数和差异像素数量一致。隔离工程 1840 文件哈希已恢复。[切换记录](cycle.tsv) 依次为场景、句柄、根数、对象数、上轮对象数、残留、日志实例、上场景已卸载、采样帧数。[详细数据](evidence.json)

已查看两版入口和 [全景拼图](cycle.png)。BridgeTest 仅 90 个差异像素，VstTest 主要是色块，两个采集场景仍是方块，Park 为待机菜单。每版检查期间 0 错误、21 条 PC 连接超时、8 条 XR 子系统不可用警告。仅验证编辑器场景切换与固定机位布局，未覆盖实际用户操作路径、识别成功、触发特效、美术验收、头显或新版 APK。

## SHA256

- Assets/Scenes/BridgeStereoFusion.unity  cf2fe114f5c537d14623ec3530c476363471811165dfcf6d4878d2fa06d7824e
- Assets/Editor/BridgeStereoBuild.cs  d6656e5068ab1d361067192f063c0f1040995a2d15d3ec7e546fdbf820e68414
- Reports/scene-cycle-20261221/bounded.ps1  1cb91338191d6e7914549b312c1c49627f31125659ef3a7d08078e0ec613880b
- Reports/scene-cycle-20261221/run.ps1  28a0a60cd52f0c8c3ad14666e34e06bae42ccd035870125fb2cb638d18459c18
- Reports/scene-cycle-20261221/Replay.cs.txt  2543be3d3e8626b6300e62f5c19e42aca89b8084182d5eb6c263c9fd99d10b1c
- Reports/scene-cycle-20261221/sheet.ps1  3cfb6babf6aac67bfed4a5307444c43114d41d619ddfc1db803d1df802bc6bf8
- Reports/scene-cycle-20261221/verify.py  d4438c4d4c65d1e129cc6b5324d7d3720f47c0a12468737745eb65fd03c76602
- Reports/scene-cycle-20261221/result.txt  e922442064c5b21e2cbe822c953028c98b9d648e39e19283aa21436f7b78d01d
- Reports/scene-cycle-20261221/evidence.json  eb55cfccd0243fdf43c696ca38e3a5323a8fb8831d32f21e544b2e5b24d6161b
- Reports/scene-cycle-20261221/cycle.tsv  bb14113e1e38fcaac8976efcd7739db9564f5b3cb72e10abfa51bdf2e188ac4b
- Reports/scene-cycle-20261221/panels.txt  3aa5f6182611b42788562ce6ac41ee9be0b5a617b4fdc93ddc3cff2671889f29
- Reports/scene-cycle-20261221/v1-bridge.png  a54b0331ba4d562c45ed0d958d6b7b9a3caf28114a011540facf57053fe6d3d5
- Reports/scene-cycle-20261221/v2-bridge.png  28d8e739eb9893f07593c6d9b71ae02ba88855d51ae21d0a138d4910f79fee16
- Reports/scene-cycle-20261221/cycle.png  dd9d6b7b6b1f4b4ece953982c1be89e09334007f79b292fa3d77694f7ae61184
