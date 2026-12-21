# PICO 手势与手柄脚本警告

2026-12-22，源提交 ff384e3fc1b1d8c09e0071d0871a2e932890d4c9，APK `ec5a4d7419555fa85f5196d41ae51871d1ba7ce9ecb39c25efbb4addd2ca2660`。沿用 [ec5a4d74 测试包](../android-stereo-20261222/README.md)。本次仅核查构建产物和源码，无需改 SDK 或重新安装其他版本。

## 头显快测

打开手部追踪，在 Confirm room → Room → Virtual test 后把右手移到菜单外。在头显内看提示，记录型号、系统版本、包编号和首次失败步骤。若无法点进菜单，先拍下入口状态。录屏避开私人信息。

|画面提示|含义与下一步|
|---|---|
|Hands: tracking unavailable|应用当帧没有找到运行中的 XR Hands 子系统。确认手部追踪已开启，记录重进应用后是否持续。|
|R: lost|有子系统在运行，右手未被追踪。把右手放到头显前并保持可见，观察能否恢复。|
|R: UI|右手正在操作菜单。移出菜单再施法，悬停 Stop 时水母应保留。|
|R: tracked|右手已被追踪。按距离提示试快速捏合、指尖画圈、张掌横挥，失败时记下交互提示。|

若手边有已授权的 ADB 设备，可以在启动后查看当前应用进程的 Unity 日志。搜索 `PXR_HandSubSystem Start` 或 `PXRLog Failed to load XRHandSubsystem.`。启动日志只说明进入启动回调。缺少日志时仍需结合画面判断。Virtual test 不验证 YOLO 或双目定位。

## 证据边界

PICO SDK 3.4.0 的两个 ControllerWithHand 基础预制体都引用了缺少对应 meta 的脚本 `510be29229b88df4f9dd7b7a4a59ee39`。左右 PICO 4U WithHand 子预制体各自按组件 ID 移除了该引用，并绑定现有 PXR_ControllerWithHandAnimator。无法据此确认缺失脚本的原始类型或其他设备型号的行为。

实际包清单含 HAND_TRACKING 权限和 handtracking=1。构建输入选择 PXR_Loader。用 Android NDK 的 llvm-nm 核对与原生构建回执绑定的未剥离库，8 个 ARM64 方法符号与生成代码匹配。检查包含子系统创建、启动、左右关节读取、运行中子系统选择和右手回调。该路径不依赖上述手柄预制体的脚本引用。仍需真机验证权限是否生效、子系统启动、追踪恢复及透视。

在原构建机项目根目录使用 Python 3.11 执行 `python Reports/pico-hand-audit-20261222/verify.py`。需保留本地 SDK、aapt、llvm-nm、rg、原构建与生成的 C++ 文件。替换版本后应更新绑定并重新核对。测试脚本 SHA-256 为 `f101972f73194b2d1af1c4041b60884f901f30e7de732a5648c2bf800bba9d97`，[证据](evidence.json) 为 `6dec9e3785bcaa65fe92a3f4061a9c6bcbce7fb8213bc8092ed6f2eb1c9d6d1d`。
