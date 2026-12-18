# Magic Wand Amusement Park

基于 Unity 和 PICO 的 MR 手势交互项目。当前主线通过 **YOLO 检测真实打火机 + 双目图像估计三维位置**，将虚拟打火机叠加到实物上，再用手势触发碳化、生命化、躲闪、变花和放大效果。

当前默认场景为 `Assets/Scenes/BridgeStereoFusion.unity`，默认跟随模式为 **VisualAverage（按拍摄间隔和移动速度滤波，召唤后逐渲染帧跟随）**。仓库同时保留桌面卡牌捕捉、AR 图像追踪和早期 MR 场景。

新增独立实验场景 `Assets/Scenes/BridgeStereoPoseFusion.unity`：保留原双目位置，增加 F2G-Pose 旋转通路。录制、Linux 推理环境、构建入口和当前验证限制见 [F2G_POSE.md](F2G_POSE.md)。真实模型推理与头显旋转尚未验收，默认主线不变。

Pose 1.11.1 / 26 已修复通信隔离：通过原 YOLO 回复携带 PC 姿态服务就绪通知，服务不可用时头显不连接姿态端口。五项实机对照测试均无 YOLO 超时，约 6.66–6.78 FPS。WSL／Ubuntu 和独立 CUDA 环境已安装，真实 F2G 官方样例推理通过，预热后约 79–117 ms；完整模型共存与实物旋转仍待验收。

Pose 1.11.2 / 27 已安装：真实模型已对 PICO 打火机帧输出有效姿态，原三帧平均定位也出现锁定。新增 PICO 原始行方向适配、模型启动预热和实测延迟适配；完整服务只监听本机 localhost。最终旋转稳定性仍在实机验收，启动方法与证据见 [F2G_POSE.md](F2G_POSE.md)。

定位修复版 **Magic MR Stereo Repair 1.10.1** 使用独立场景 `Assets/Scenes/BridgeStereoRepair.unity`，完全移除场景中的 F2G 客户端，保留原双目与三帧平滑，并增加限量左右图、检测框及匹配失败诊断。已构建并安装，真实打火机定位和点赞召唤待实机验收；操作与记录见 [STEREO_REPAIR.md](STEREO_REPAIR.md)。

## 开发快照状态（2026-11-09）

本分支备份特效与内部结构优化、双目诊断、F2G 姿态实验及检测服务改动，尚未作为稳定版本验收。最新特效说明见 [VFX_POLISH.md](VFX_POLISH.md)。

文中此前的构建、安装与回放结果是对应日期的实验记录，不代表当前全部修改已经重新验证。最近一次 Python 回归尝试出现错误和本机 socket 超时，已停止，原因尚未确定；当前快照未重新完成 Unity 编译和头显验收。旋转稳定性、定位召唤和最新特效需继续验证。

日志、回放图像、APK 和本机推理环境未纳入本次提交。新机器需按文档配置 PICO SDK、Python 与 F2G 环境；文档中 `.codex-tmp/` 的历史证据路径不会随克隆提供。

## 当前功能与限制

- PICO 采集双目图像，PC 端 YOLO 返回打火机检测框，Unity 使用对应帧的双目结果与拍摄姿态计算世界位置。
- 首次让直立打火机完整可见并保持静止，完成位置、底部和高度标定；右手点赞确认后显示虚拟模型。
- 默认只跟随实物的三维平移，保留首次标定尺寸与召唤朝向，**不估计实物旋转**。
- 以拍摄时间识别重复和乱序测量。慢速时加强防抖，快速移动时减少滤波历史。大跳变需要连续确认，遮挡后按丢失时间决定是否重新确认。预测默认关闭。
- 视觉模式下，左手不会接管模型位置。召唤后短暂漏检时，以最近一次已应用的 YOLO 测量为起点，在 400 ms 内最多尝试 5 次局部图像追踪和双目测距。证据不足时保持最后位置。
- Inspector 中可选择 `HybridGrip` 使用历史手部接续模式；它不是当前默认模式。
- 已有编辑器合成回归检查；定位精度、延迟和遮挡恢复效果仍需 PICO 实机验证，不能把滤波参数或内部误差指标当成实测精度。

主场景以 60 FPS 为发送目标。左右相机均支持且能启动 60 Hz 时使用该档位，否则尝试双方都支持的 30 Hz。JPEG 编码和 TCP 写入在后台执行，最多同时等待两个结果。调试面板上的 CAM cfg 是相机配置，TX、RX 和 3D 分别是实测发送、回包和有效三维位置更新频率。详见 [1.10.10 测试包与跟随说明](STEREO_YOLO.md) 和 [电脑回放记录](outputs/pico-yolo-fps60-20261214/README.md)。

## 环境

| 项目 | 当前配置 |
| --- | --- |
| Unity | `6000.0.26f1`，安装 Android Build Support |
| 渲染 | URP `17.0.3` |
| 手部与 XR | XR Hands `1.5.1`、OpenXR `1.13.2`、PICO SDK |
| AR 场景 | AR Foundation / ARCore / ARKit `6.0.7` |
| PC 检测 | Python、Ultralytics、OpenCV、PyTorch |
| 设备连接 | 支持所用 PICO 相机接口的头显，开启手部追踪、USB 调试及相机相关权限 |

`Packages/manifest.json` 中的 PICO SDK 当前引用本地路径 `file:D:/Unity/PICO`，首次打开前需要改为自己的 SDK 位置。

## 快速运行当前 MR 场景

### 1. 启动 PC 检测服务

在项目根目录执行：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r object-detection-demo/requirements.txt
.\.venv\Scripts\python.exe object-detection-demo/tcp_server.py --headless
```

上述命令在后台处理 PICO 相机图像，关闭 PC 预览窗口。

本机已有 CUDA 环境时可以直接运行以下命令。只在电脑本地监听 USB 转发端口。

```powershell
.\object-detection-demo\.venv-gpu\Scripts\python.exe object-detection-demo\tcp_server.py --headless --host 127.0.0.1 --device 0
```

无预览、FP32、640 推理尺寸的 CUDA 服务默认尝试 CUDA Graph。启动日志应显示 `Predictor device: cuda:0` 和 `CUDA graph enabled`。追加 `--no-cuda-graph` 使用常规推理。CPU、不同输入形状以及捕获失败的情况仍可走常规路径。

当前定位与姿态服务共用 `object-detection-demo/detector_config.py` 中的权重、imgsz=640、iou=0.7。定位 TCP 服务现默认保留 conf≥0.28 的最多 5 个候选；Unity 首次锁定要求 ≥0.5，低分框仅用于有近期可靠双目证据的同一目标接续。姿态服务仍默认 conf=0.399，联调姿态实验时请给定位服务显式添加 `--conf 0.399`，保持服务身份匹配。加载的权重为：

```text
object-detection-demo/weights/best_yolo26n_modern_v9_35e.pt
```

定位服务、姿态服务和调试窗口默认使用 V9。启动时请核对控制台输出的权重名称。要回退到 V6，在 `object-detection-demo/detector_config.py` 中将 `ACTIVE_VERSION` 改为 `"v6"`，然后重启已运行的服务和调试窗口。PC 端切换模型无需重装 APK。训练资料与检测工具见 [object-detection-demo](object-detection-demo/README.md)。

### 2. 连接头显

通过 USB 连接并授权调试，在已安装 Android Platform Tools 的终端执行：

```powershell
adb devices
adb reverse tcp:5005 tcp:5005
```

当前场景的连接地址为 `127.0.0.1:5005`，通过 USB 反向转发访问 PC 服务。重新连接设备后如无法连接，请重新执行转发命令。

### 3. 构建与安装

跟随测试包 `Magic MR Box Debug` 使用 `PicoPositionFixBuild.Run`，直接打包现有场景。对应包名、版本、测试步骤与日志见 [跟随测试说明](STEREO_YOLO.md)。下面的通用菜单构建生成另一个应用。

在 Unity 中确认 PICO SDK 和 Android 环境可用，然后选择：

**Bridge → Build Stereo YOLO APK**

该菜单会生成花朵资源、执行集成检查，并从 `BridgeTest` 重新配置和保存双目场景；它会覆盖生成场景，请先保存需要保留的手工场景调整。

| 项目 | 菜单构建结果 |
| --- | --- |
| APK | `Builds/Android/BridgeStereoFusion.apk` |
| 应用名 | `Magic MR Stereo YOLO` |
| Android 包名 | `com.yn.picmagicmr.stereo` |
| 版本 / versionCode | `1.10.0` / `22` |
| 构建类型 | Development，关闭自定义签名 |

菜单结束后恢复原来的应用标识、名称、版本和签名选项，因此 Project Settings 中保存的版本号可能与上述 APK 版本不同。菜单也会关闭 Spatial Mesh，当前双目定位不依赖场景网格。

```powershell
adb install -r Builds/Android/BridgeStereoFusion.apk
```

先启动 PC 服务，再在头显中打开应用。

### 4. 标定、召唤与施法

1. 让直立打火机完整进入视野，保持静止，等待定位和标定就绪。
2. 右手在目标附近做点赞并停稳约 0.3 秒，确认召唤。
3. 按提示张开手掌约 0.15 秒，再开始施法。
4. 缓慢移动实物，观察模型平移跟随；短暂遮挡后重新露出机身，检查定位恢复。

| 操作 | 效果 |
| --- | --- |
| 右手快速捏合后松开 | 外观：烧焦材质与烟雾 |
| 右手伸食指画闭合小圈 | 生命：眼睛、呼吸等生命化效果 |
| 右手张掌快速横挥 | 规则：短暂侧向躲闪，再回到实物锚点 |
| 右手握拳后张开 | 解构：隐藏打火机并生成花朵 |
| 双手张开并向两侧拉开 | 放大：逐次增大，达到 3 倍上限后再次触发展示内部示意结构 |
| 左手靠近 Reset 按钮并捏合保持约 0.3 秒 | 清除效果，重新定位和召唤 |

右手施法需要先进入目标附近约 20 cm 的范围；外圈容差用于衔接动作，不代表可从远处开始施法。统一手势冷却为 0.35 秒，复位和双手放大另有各自保护条件。当前变花使用“握拳后张开”，不是旧 README 中的响指。

### 手部施法特效（当前工作区新增）

`RightHandSpellVfx` 为召唤和五种变换提供手部反馈，由手势识别与调度代码自动创建，无需手工挂载到场景。当前工作区包含以下效果：

| 动作 | 手部与目标反馈 |
| --- | --- |
| 点赞召唤 | 拇指处金色进度光环，召唤成功后播放传递光脉冲和目标光环 |
| 捏合施法 | 指尖橙红火星，接受施法后播放传递光效与目标光环 |
| 食指画圈 | 青绿色指尖光轨，接受施法后释放生命化光效 |
| 张掌横挥 | 淡蓝风痕，接受施法后沿挥动方向释放笔画 |
| 握拳后张开 | 握拳时金色蓄力火星，接受变花后释放花瓣轮廓与传递光效 |
| 双手拉开放大 | 金色光丝连接到目标；左手关节可用时补充左手光丝 |

预览只反馈手型和运动，不触发物体变化，也不表示施法已被接受。完整施法特效在 `GestureManager` 通过状态、距离和冷却检查，并调用物体效果后播放；召唤光效则在召唤成功后播放。

特效采用世界坐标，最多复用 80 条效果笔画，另有一条指尖轨迹。超过约 0.15 秒没有有效手部采样时清除画圈轨迹，已发射笔画按各自寿命消退；复位或禁用特效组件时清除全部笔画。

当前花瓣是发光轮廓。物体变化流程与传递光效在同次施法中启动，**尚未实现光点抵达目标后才触发变化**。PICO 上的亮度、真实物体遮挡、双眼一致性和帧率仍需实机验证。

编辑器检查入口：**MagicMR → Checks → Right Hand Spell VFX**。检查内容包括 shader 编译、无有效手部输入时不释放、五种效果、笔画池上限、复位清理、召唤和组件禁用，并调用手势回归检查。检查通过不代表已完成实机画质或性能验收。

## 状态与排查

| 状态或现象 | 检查方向 |
| --- | --- |
| `PC_DISCONNECTED` | PC 服务、USB 授权及 `adb reverse`；客户端会自动重连 |
| `NO_LIGHTER` | 目标是否完整可见、尺寸是否足够、当前模型是否能识别 |
| `LighterTooSmall` | 检测框太小，无法可靠进行双目纹理采样 |
| `NoReliableLighterDepth` | 当前双目匹配未通过，检查纹理、遮挡和图像质量 |
| 遮挡时模型停住 | 默认视觉模式保持最后位置；露出实物以恢复测量 |
| 手势被阻止 | 查看面板反馈，检查召唤状态、手部追踪、距离和动作冷却 |

日志标签包括 `[StereoCapture]`、`[StereoYOLO]`、`[Registration]`、`[FollowMetrics]` 和 `[MagicMR]`。`Distance` 表示拍摄时头部中心到测量点的直线距离，`Z` 表示左相机光轴深度，两者含义不同。

启用实验会话并生成日志后，可导出：

```powershell
adb pull /storage/emulated/0/Android/data/com.yn.picmagicmr.stereo/files/StudyLogs/ ./StudyLogs/
```

实际日志位置也可从 `[DataLogger] Session started` 输出中确认。

## 场景入口

| 场景 | 用途 | 当前构建状态 |
| --- | --- | --- |
| `BridgeStereoFusion` | YOLO + 双目定位、视觉跟随与手势魔法 | 默认启用 |
| `BridgeTest` | 原始识别桥接场景，也是双目场景生成源 | 未启用 |
| `MagicMR` | 早期 MR 手势场景 | 未启用 |
| `VstTest` | 透视测试场景 | 未启用 |
| `SampleScene` | AR 参考图追踪与卡牌捕捉 | 未启用 |
| `DesktopCaptureDemo` | 电脑点击 Cube，转换为卡牌并飞入背包 | 不在当前构建列表 |

以上场景均位于 `Assets/Scenes/`。桌面 Demo 可直接在编辑器 Play；AR 与 MR 功能需要对应设备和配置。恢复旧桥接版本时需切换构建场景，并按需恢复 Spatial Mesh 设置。

## 代码与资源

| 目录 / 文件 | 内容 |
| --- | --- |
| `Assets/Scripts/Perception/Stereo/` | 双目采集、几何投影、视觉位置平均、历史手部跟随 |
| `Assets/Scripts/Perception/` | TCP 通信、识别结果处理、锚点与目标绑定 |
| `Assets/Scripts/MagicMR/` | 手势规则、召唤、效果、复位和实验日志 |
| `Assets/Editor/` | 场景构建、模型生成与编辑器回归检查（含 `RightHandSpellVfxChecks`） |
| `Assets/MagicMR/` | 花朵 prefab、模型网格、材质、shader 和音效 |
| `Assets/Resources/MagicMR/HandSpell.shader` | 手部施法特效使用的 URP 加法混合 shader |
| `object-detection-demo/` | PC 检测服务与部署权重 |
| `Tools/` | 数据审查、标注整理、模型训练与报告脚本 |
| `STEREO_YOLO.md` | 双目主线实现说明与历史验证记录 |

`FollowPerformanceChecks`、`VisualAverageChecks`、`StereoIntegrationChecks`、`TabletopGestureChecks` 等提供合成检查入口。它们用于验证算法和集成行为，不替代头显上的实际叠加测试。

## Git 提交范围

提交源代码、场景、所需模型和材质、对应 `.meta`、项目配置、文档及 `.gitignore`。生成的模型网格只要被场景或 prefab 引用，也属于需要保留的项目资源。

本次手部特效需配套提交 `RightHandSpellVfx.cs`、`HandSpell.shader`、`RightHandSpellVfxChecks.cs` 及各自 `.meta`，同时保留手势识别、调度和复位代码的接入改动。只提交 README 不会让已有版本获得这些效果。

`.gitignore` 已排除：

- Unity 缓存、构建目录、APK、Python 虚拟环境和缓存。
- `.codex-tmp/`、`tmp/` 和 `Assets/XR/Temp.meta`。
- `Find lighter/` 根目录的 ZIP、列出的新增审查及标注副本、v5 / v6 / v7 合并数据集。
- `Find lighter/runs/` 下未跟踪的训练输出、检查点、图表和结果归档。

忽略规则保留本地文件，但这些文件不会随克隆下载；复现实验需要另外准备原始数据与相关产物。已被 Git 跟踪的历史训练文件不会因为新增规则而自动移除。不要整体忽略 `Assets/` 或所有 `.meta`，也不要将训练输出目录与实际部署权重目录混淆。
