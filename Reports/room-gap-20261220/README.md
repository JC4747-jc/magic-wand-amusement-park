# 出租屋 C · 首次渲染与手部断流

2026-12-20，父提交 e621ee8f81a6573a7e0e12df58c41250862a215f。前轮 jelly-trails r2 记录同一时刻窗口关闭、Virtual effects stopped、手采样间隔 173.76 ms。ParkController.Update 中 XR 手部超时 150 ms 进入 ResetHandInteraction，ParkActor.EndHandInteraction 调用 FinishFantasyExit 同时清除湖面和灯。目标识别与手部输入独立。仅在原四效果、过期、同实例恢复、重新手势及显式中断检查完成后，追加直接调用 Wind 的隔离测试。灯可见时停送手样本，持续发识别回包，确认阈值内灯保留，约 208 ms 后仍选中且收到新回包，灯关闭。此测试验证清场路径，不能确定历史卡顿的唯一来源。

只在水母初始化时预热其 URP 单个基础变体，脉冲三次方采用连乘。未放宽任何失跟时限。r1 原运行时代码加采样，r2 中间预热版，r3 最终版重新导入着色器。三次桌面回放通过，verify.py 核对 r1 和 r3 各 1864 项输入、147 项回放绑定和 1840 项恢复，需原本地测试工程、日志及采集文件。run.ps1 保留 r3 编号，重复运行须使用新编号。

![主相机局部，上排 r1 下排 r3](comparison.png)

r3 编辑器报告预热一次 153.27 ms，代价集中到初始化。20 个 C 取样帧中最大帧间隔 15.46 ms，含渲染读回最大 6.11 ms。r1 分别为 15.26 和 6.68 ms。两轮均未复现自然中断，不能据此宣称整体提速。C 期间湖面进度保持 1，r3 角落透明度为零。未测全新机器无缓存启动、在线识别、Android 或 PICO 立体变体。

## SHA256

- Assets/Scripts/MagicMR/NaturalJellyfish.cs  d01641bf2d64d92058d19b7847466ff75e865c551f51463e83ce7f2d2456e1e0
- Assets/MagicMR/NaturalJellyfish.shader  93bf2e35768899e21d85ec22a603b8d998a43e6cce577d2be2873a8a5bb215af
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  ec2d9cb27ca9f6d1b8d82317c472a6618ce4de93036dda7f431c0735f6924d68
- Reports/room-gap-20261220/run.ps1  6d66d7a2e79328ef58bd10ad61ec14e51094fb5bdf568d82cf4dc9cd6cb2757f
- Reports/room-gap-20261220/verify.py  8d725ca7d79464c60ca55acdb6741ebfdd6834dc12c916d2ed1c3e2528af2dd1
- Reports/room-gap-20261220/comparison.png  e2933d0a3d99bcf2bfd27ff88286b1908098f542f3035ef154a39da7695ba336
- Reports/room-gap-20261220/result.txt  dc9900dea3b6ba535582b9640c6de02b96e6b1867b971d7a497cbbe0f33b35a2
- Reports/room-gap-20261220/trace.txt  f789fa381cdd3b3b7115c9962e4cb277da9feaaed620dd6cb83ab923dd2becfe
- Reports/room-gap-20261220/evidence.json  6b0d6da5b81f308be4a113563ea9e773a376f63c3412bf655823c22aa70bf694
