# 14 个场景与 32 个动作的核对范围

2026-12-21T21:46:45.6696182Z · mr/jc c08b816f64a777d046ec0561037622ec82ffc818 · APK SHA256 5c6afcdba42a97abcc6a1adabec977f5a3b5eb7cfe64d1616f48e07d2b1cd329

[逐项对照表](coverage.csv) 保留计划用语和实际测试内容。[检查记录](audit.json) 列出原始文件摘要、16 条警告及两个历史时间线。Windows 编辑器以相同的 1860 个构建输入启动八个场景，隔离工程恢复 1840 项。复核命令为 python Reports/scene-check-20261222/check.py 1，依赖本机原始产物。

| 场景 | 已查看的启动画面 | 仍需核对 |
|---|---|---|
| [BridgeStereoFusion](BridgeStereoFusion.png) | 主入口显示共享菜单和断开状态 | 真实取流、定位、手势 |
| [BridgeStereoPoseFusion](BridgeStereoPoseFusion.png) | 姿态不可用提示 | F2G 联动 |
| [BridgeStereoRepair](BridgeStereoRepair.png) | 定位等待提示 | 修复与诊断 |
| [BridgeTest](BridgeTest.png) | 准星和断开提示 | 实际输入 |
| [MagicMR](MagicMR.png) | 中文校准提示和对齐目标 | 头显校准 |
| [VstTest](VstTest.png) | 黑底深绿方块 | 真机透视和恢复 |
| [SampleScene](SampleScene.png) | 天空与立方体 | 真机图像追踪 |
| [DesktopCaptureDemo](DesktopCaptureDemo.png) | 天空与立方体 | 实际交互体验 |

八个场景各有一个活动相机，零错误日志。八条编辑器通信端口警告，四条 Bridge 连接超时，SampleScene 四条 XR/AR 子系统警告。[旧采集动画](../capture-canvas-20261221/README.md) 两个场景分别核对场景文件、CaptureTo2D.cs 和十项原始产物，未复跑或认定完整工程相同。

其余六个 Park 场景由[已保存菜单与合成动作](../matrix-5c6afcdb/README.md)覆盖，打人柳与四季树共用 ParkTree。另有 ForestBlockout 随包，不计入这 14 项。28 个动作有虚拟证据，打火机四项暂停。石像 C 原创故事与讲史有差异，不能认定史实讲解通过。出租屋 A 和 B 需按最新透视要求核对风格和雪山湖窗口。所有条目的现场识别、真实手势与 PICO 体验均未据此验收。
