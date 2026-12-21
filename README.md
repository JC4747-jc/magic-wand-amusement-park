# Magic Wand Amusement Park

基于 Unity 和 PICO 的 MR 手势交互项目。当前主线通过 **YOLO 检测真实打火机 + 双目图像估计三维位置**，将虚拟打火机叠加到实物上，再用手势触发碳化、生命化、变花、放大、冰封、像素化和拼贴效果。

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
| 版本 / versionCode | `1.19.0` / `50` |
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
| 右手拇指和食指快速捏合后松开 | 外观：烧焦材质与烟雾 |
| 右手伸出食指，在空中向下或向前轻点两次，每次点出约 2–3 cm 后收回，约 1 秒内完成 | 生命化，真实机身长出四肢和表情，移动实物即可驱动角色 |
| 右手短握拳后马上张开，建议握约 0.2–0.4 秒 | 解构：隐藏打火机并生成花朵 |
| 双手张开并向两侧拉开 | 放大：逐次增大，达到 3 倍上限后再次触发展示内部示意结构 |
| 右手张掌，掌心朝下，在目标旁向下压约 7–10 cm | 混合冰封，清除之前的变换，外壳结霜后长出冰晶，最后合成冰块 |
| 冰封完成后，在目标旁张开右手，向左或向右快速横挥至少 8 cm | 隔空碎冰，双目补景最多 5 秒，随后恢复 |
| 右手握拳保持 0.65 秒 | 像素化，马赛克从外壳凸起，形成 346 个立方体 |
| 像素化完成后张掌 0.22 秒，移动右掌，再握拳 0.20 秒 | 方块散开、跟随手掌、重组为像素打火机 |
| 右手比 V 保持 0.35 秒，摊手后再比 V | 首次贴上静态图稿，之后在动态拼贴和静态图稿之间切换 |
| 右手倒赞保持 0.5 秒 | 清除当前变换，保留召唤、当前位姿和追踪，直接继续施法 |
| 左手靠近 Reset 按钮并捏合保持约 0.3 秒 | 清除效果，重新定位和召唤 |

右手施法先进入目标附近约 25 cm 的范围。常规手势冷却为 0.5 秒。短握变花需要至少握 0.12 秒，未进入像素化时在松拳后 0.7 秒内张掌。伸直食指、其余三指弯曲时优先识别点按。像素化方块漂浮时握拳召回。冰封期间握拳不会触发任何变换。普通状态横挥不触发效果。

### 正式版拼贴（BridgeStereoFusion 1.19.0）

[切换动图](outputs/collage-main/switch.gif) · [静态图稿](outputs/collage-main/print.png) · [动态拼贴截帧](outputs/collage-main/remix.png)

1. 直立放置蓝色打火机，点赞召唤并张掌解锁。把右手移到打火机旁约 10–15 cm，尽量露出机身。
2. 伸直食指和中指，无名指与小指弯曲，拇指远离食指。比 V 保持 0.35 秒，首次贴上 Riot Print 原图。
3. 摊开右手再比 V，进入 Riot Remix，八层图案自动变化。再次摊手比 V 可恢复原图。一直保持 V 只触发一次。
4. 右手倒赞 0.5 秒揭下拼贴并保留虚拟打火机。下次从静态图稿开始。

启动拼贴会清除碳化、生命化、变花、放大和内部结构。冰封和像素化期间需要先退出当前效果。拼贴期间可切换模式或倒赞解除，其他变换暂停。左右眼轮廓不一致或过期时暂停图案并显示虚拟外壳，轮廓恢复后继续。左手 Reset 清空拼贴和登记状态。

`RiotReview.BuildMain` 使用 109 号录像第 548 帧的左眼照片离线生成切换预览，检查来回切换后的图像是否一致，再构建主场景。动图单独编码，预览只展示图案及揭贴过程。实机还需检查移动时的双眼对齐、遮挡和手势识别。

### 统一解除手势（BridgeStereoFusion 1.19.0）

右手握拢四指，伸直拇指向下保持 0.5 秒。只要头显能看到右手即可，无需靠近打火机。出现约 0.6 秒的白金色光波后，松开右手即可再次施法。持续倒赞只触发一次，手势中途丢失追踪会重新计时。

倒赞可清除碳化、生命化、变花、放大及内部结构，也可在结冰、冰封、碎冰消失和像素化各阶段使用。虚拟打火机恢复原始外观和尺寸，保留当前位置、朝向和登记状态。已经处于初始状态或还没召唤时，倒赞不会产生变换。需要重新定位和召唤时使用左手 Reset。

独立测试版 [Riot Print](outputs/collage/README.md) 和 [Riot Remix](outputs/riot-remix/README.md) 继续自动定位，右手比 V 保持 0.35 秒贴上，右手倒赞 0.5 秒揭下。Prism 的实物追踪模式使用相同的解除手势。批处理入口为 `BridgeStereoBuild.BuildGestureUpdates`。

### 生命化（BridgeStereoFusion 1.18.0）

[实拍单帧叠加](outputs/life/tabletop.png) · [动作演示](outputs/life/motion.gif) · [跑步](outputs/life/Run.png) · [倾斜](outputs/life/Alarm.png) · [离桌](outputs/life/Lifted.png) · [眩晕](outputs/life/Dizzy.png)

让蓝色打火机直立在桌面完成召唤，张掌解锁后用右手食指双点。虚拟外壳会隐藏，实物就是角色的躯干。移动时尽量露出蓝色机身，保持双目相机都能看到它。倒赞后四肢和表情消失，原虚拟外壳恢复。

| 移动方式 | 角色反应 |
| --- | --- |
| 静置 | 微笑、眨眼、摆臂，约 8 秒后犯困并打哈欠 |
| 沿桌面移动 | 慢走、快跑，手脚交替摆动，眼睛看向移动方向 |
| 快速移动后停住 | 向前伸手，露出惊讶表情 |
| 左右倾斜 | 伸臂维持平衡，角度增大时抬脚、露出惊恐表情 |
| 从桌面提起 | 双手举起，双腿悬空摆动 |
| 连续快速往复移动 | 四肢随惯性摆动，眼睛变成旋涡 |
| 放回桌面 | 弯腿缓冲，松一口气后恢复站立 |

高度相对召唤时的桌面计算，离桌约 2.4 cm 判为提起，降到约 1.2 cm 内判为落地。地面移动速度约 4.3 cm/s 开始走，约 20.5 cm/s 进入跑步。左右倾角由两眼中可见的蓝色区域估算，约 14° 开始平衡，超过 31° 进入惊恐状态。估算只覆盖面向用户的左右倾斜，遮挡或蓝色背景可能影响结果。双眼估计不一致时短暂保留上一次角度，随后回正。定位和机身轮廓都丢失时隐藏角色，恢复时清空速度记录。

批处理入口为 `LighterLifeReview.Preview`，`LighterLifeReview.Build` 还会构建正式场景。实拍预览使用第 110 段录像第 1787 帧的左眼画面和估计相机角度。动作演示使用项目里的橙色模型和模拟轨迹，便于检查表情与四肢。两者均为 Unity 离线渲染。实机需验证双目贴合、遮挡恢复、移动延迟和帧率。

### 21 像素化（BridgeStereoFusion 1.18.0）

[完整动画](outputs/voxel/voxel.gif) · [马赛克](outputs/voxel/phase-24.png) · [立体成形](outputs/voxel/phase-59.png) · [散开](outputs/voxel/phase-101.png) · [召回](outputs/voxel/phase-145.png)

1. 蓝色打火机竖立在桌面，点赞召唤并摊开手解锁。右手放在目标旁约 10–15 cm，保持相机能看见外壳。
2. 右手握拳保持 0.65 秒，看到开始像素化即可松手。启动时清除之前的变换，成形约需 1.85 秒。
3. 看到 `PIXEL / Open palm to scatter` 后张开右手 0.22 秒，方块散开。缓慢移动手掌，方块群会跟随掌心上方的目标点。可以把手移出启动范围，方块群的移动范围约为实物周围 28 cm。
4. 握拳 0.20 秒，方块沿弧线重组为像素打火机，张掌后可再次散开。倒赞 0.5 秒可从任一阶段恢复普通虚拟打火机。散开持续 10 秒或手部追踪丢失 1.2 秒时会自动召回并退出。整次施法最多持续 30 秒。

`VoxelSurface` 使用左右眼各自的外壳遮罩。6 × 18 格色板由左眼首帧亮度和预设的蓝、青、橙、紫色组合生成。立体轮廓按打火机高度缩放，346 个方块共用一个网格，`VoxelBlocks` 在 GPU 上计算凸起、旋转、跟随和重组。补景沿用冰封的逐行插值，复杂纹理上可能有模糊或接缝。实物始终在原处。双目画面超过 0.15 秒未更新时隐藏效果并暂停，持续缺失超过 0.65 秒后退出。

`VoxelReview.Render` 用[左眼实拍单帧](outputs/ice/110-1787.jpg)和模拟手掌路径离线渲染预览。`VoxelReview.RenderAndBuild` 会继续构建当前正式场景。实机需验证短握变花与长握像素化的区分、移出范围后的跟随、握拳重组、倒赞解除、双眼对齐与帧率。

### 混合冰封与碎冰（BridgeStereoFusion 1.18.0）

[完整动画](outputs/ice/hybrid.gif) · [结霜](outputs/ice/phase-22.png) · [长出冰晶](outputs/ice/phase-44.png) · [合拢](outputs/ice/phase-56.png) · [冰封完成](outputs/ice/phase-69.png)

预览采用第 110 段录像的[第 1787 帧左眼图像](outputs/ice/110-1787.jpg)，使用 Unity 运行时网格与材质离线渲染。镜头角度为估计值，碎冰由模拟右手向右横挥触发。没有同步右眼和头部姿态，不能用它判断实机双目对齐或帧率。批处理入口为 `IceReview.Hybrid`。

在浅色、少纹理的桌面上竖放蓝色打火机，召唤完成后在旁边 10–15 cm 处张掌，掌心朝下，在 0.1–0.65 秒内下压至少 7 cm。保持外壳可见，避免遮挡镜头。看到 `ICE / Swipe left or right to shatter` 后在旁边张掌快速横挥约 10–15 cm。保持在目标附近，左右方向均可，碎片会顺着挥动方向偏移。实物始终留在原处，无需碰触或敲击。启动后 20 秒未打碎会自动恢复，左手 Reset 也可退出。

双目轮廓稳定时，冰封用时约 2.45 秒。各阶段有重叠。

| 启动后 | 画面 |
| --- | --- |
| 0 秒 | `IceFrost` 使用左右眼各自的外壳、前景和亮度遮罩逐像素绘制分枝霜纹。 |
| 0.58 秒 | `IceBuds` 从根据外壳宽度估计的环形表面长出 64 根六棱冰晶，共用一个网格。 |
| 1.55 秒 | 冰壳由下向上扩张，逐层包裹冰晶。 |
| 2.45 秒 | 冰块封闭，关闭霜层和冰晶。取得新鲜补景后可张掌横挥打碎成 32 块。只计算就绪后的动作，横向位移至少 8 cm，平均横向速度至少 0.45 m/s。 |

冰晶的附着位置由高度和投影宽度近似确定，未重建实物背面的精确形状。生长中失去双目轮廓时暂停并隐藏效果，恢复后继续。

`IceSpell` 复用双目定位和 `RiotStencil` 轮廓拟合。左右眼分别沿打火机每一行从两侧背景取色并插值，边缘渐隐，按曝光时的头部姿态投影到目标深度。双目不一致、轮廓缺失或相机数据过期时暂停碎冰或提前恢复。复杂纹理、手部遮挡、反光和快速转头可能露出实物边缘，遮挡区域内的真实细节无法用两侧插值恢复。

用 Unity 菜单 **Bridge → Build current Stereo Fusion with Ice** 构建当前正式场景，输出 `Builds/Android/BridgeStereoFusion.apk`。实机验收时检查左右眼边缘、碎片落点、遮挡时恢复、Reset、横挥碎冰与普通状态横挥无响应。

### 右手施法 · 隐形魔法棒

`BridgeStereoFusion` 使用右手作为隐形魔法棒。进入施法范围后，食指会亮起白金色四角星，移动时留下约 0.26 秒的光轨。手势识别器和调度器自动创建 `RightHandSpellVfx`，无需手工挂载。

| 动作 | 手部与目标反馈 |
| --- | --- |
| 点赞召唤 | 拇指星芒聚合，金色流星命中后光环自下而上扫过机身 |
| 捏合松开 | 指间火种、弧形焰尾、命中余烬 |
| 食指双点 | 第一次点按留下绿星，第二次释放交织双星和心跳涟漪 |
| 右手比 V | 两个指尖分别出现粉色与银色星芒，施法命中后切换拼贴 |
| 短握后张开 | 掌心粉金花瓣沿双螺旋飞向目标，命中后衔接原有的变花动画 |
| 双手拉开 | 紫色光丝随拉伸绷紧，达到放大上限后再次施法出现几何结构线 |
| 掌心下压 | 五指亮起，六角雪花沿五道光丝飞向目标 |
| 冰封后横挥 | 冰封完成且双目补景可用时，指缘出现银蓝光线，横挥斩出月牙 |
| 长握及方块操控 | 允许像素化时，握拳 0.40–0.65 秒内花瓣转为方块。漂浮时光丝跟随方块群，再握拳时光点回到火机 |
| 倒赞 | 清除成功后，当前元素转为金色星尘飞回拇指，保留原有清除波和召唤登记 |

蓄力预览读取已有手势状态。召唤、常规变换、冰封、碎冰和初次像素化通过各自的识别检查后，由 `GestureManager` 按 `RightHandSpellVfx.Travel` 在 0.12–0.24 秒后判定命中并启动变换。飞行期间不重复施法，目标丢失、复位或暂停会取消待命中的动作。倒赞和方块操控保持原有响应时机。Riot 和 Prism 的自定义展示保留原调用时机。

`SpellMesh` 用一个动态网格绘制星芒、细光丝、花瓣与几何纹样，复用 40 个轨迹点和 3 个施法记录。手部采样过期 0.15 秒后停止预览，已发射的魔法仍可命中有效目标。

编辑器检查入口为 **MagicMR → Checks → Right Hand Spell VFX**。批处理入口 `StardustReview.Stills` 和 `StardustReview.Replay` 使用项目内的 XR Hands 模型和模拟轨迹，输出静帧或 48 fps 序列到 `.codex-tmp/stardust/`。演示采用独立场景，模拟变换时机，不包含头显透视背景。PICO 上的亮度、遮挡、双眼一致性与帧率仍需实机验证。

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
| `Assets/Resources/MagicMR/HandSpell.shader` | 手部施法使用的 URP 透明着色器，支持双眼实例化 |
| `object-detection-demo/` | PC 检测服务与部署权重 |
| `Tools/` | 数据审查、标注整理、模型训练与报告脚本 |
| `STEREO_YOLO.md` | 双目主线实现说明与历史验证记录 |

`FollowPerformanceChecks`、`VisualAverageChecks`、`StereoIntegrationChecks`、`TabletopGestureChecks` 等提供合成检查入口。它们用于验证算法和集成行为，不替代头显上的实际叠加测试。

## Git 提交范围

提交源代码、场景、所需模型和材质、对应 `.meta`、项目配置、文档及 `.gitignore`。生成的模型网格只要被场景或 prefab 引用，也属于需要保留的项目资源。

手部特效依赖 `RightHandSpellVfx.cs`、`SpellMesh.cs`、`HandSpell.shader` 及各自的 `.meta`，并配套使用手势识别、调度、冰封、像素化和复位代码。

`.gitignore` 已排除：

- Unity 缓存、构建目录、APK、Python 虚拟环境和缓存。
- `.codex-tmp/`、`tmp/` 和 `Assets/XR/Temp.meta`。
- `Find lighter/` 根目录的 ZIP、列出的新增审查及标注副本、v5 / v6 / v7 合并数据集。
- `Find lighter/runs/` 下未跟踪的训练输出、检查点、图表和结果归档。

忽略规则保留本地文件，但这些文件不会随克隆下载；复现实验需要另外准备原始数据与相关产物。已被 Git 跟踪的历史训练文件不会因为新增规则而自动移除。不要整体忽略 `Assets/` 或所有 `.meta`，也不要将训练输出目录与实际部署权重目录混淆。
