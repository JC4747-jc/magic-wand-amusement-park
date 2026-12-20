# 像素虫 · 六拍音符

2026-12-21。父提交 e5a8d04a30152c0bbfc0a90c0e86775cbcc40491。B 由通用黄色星星改为六枚青粉交替的双音符和十颗随拍粒子。音符网格 56 顶点、108 三角形，沿用缓存和原 32 槽池。C 继续使用金色星轨。不修改识别、音频或手势阈值。

preview.png 从左到右是旧 B、当前 B、舞步归中和 C。沿用相同取景方式，在不同动作时刻截取。steps.png 是蟑螂、蜘蛛各两种外观的完整镜头。两张图已查看。固定机位某些角度同侧音符仍有局部重叠。

Unity Editor 最终 e 与 dance3 分别绑定 1858 项输入，最低可用内存采样 4.56 GiB。沿用上轮 BridgeStereoFusion 菜单手动选 Bugs，回放候选 YOLO 两张开发图的检测结果，保留 UNVALIDATED，重复单帧且模拟双目、头姿和手势。两种虫 A/B/C/D、重复奖励拒绝、撤销与清理通过。B 三枚音符展开后截图，归中后再确认音符消失且未丢选中，C 检查 24 星与零音符。另用虚拟目标复测四组六拍、腿部 IK、锚点、撤销和中断复位，16 张 960×640 舞步采样图的前景均未触边。仅限采样画面。

首次固定时间检查过早，改为按可见音符数量等待。补测消失时需维持回放供帧以免触发 0.65 秒失跟。先前近景裁切经二次调整后通过。prepare.py 基于父版生成脚本，PowerShell 7 沿用上轮基线检出目录和有界启动器。verify.py 依赖本地原始运行目录与上轮输入。未验证连续在线识别、自动发现、PICO 或更新 Android 包。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  d5a9ac652fa3435b843bebb75dae0442b491d32ed0ca641dc1099fadfffb3b1c
- Assets/Scripts/MagicMR/ParkFeedbackMeshes.cs  3dcb70d7fcc7698ce98ed438081f0cf10f6b127efad57cc288a85d512abf542c
- Reports/bug-beats-20261221/prepare.py  4ce135d007e0e2c7e27ce820caf4235666653d556475c1d1c9f7c4d5d5748e73
- Reports/bug-beats-20261221/Replay.cs.txt  c9d83d88fa1aecbb054a48972d64f61e50d7e7c2e79b9af90195e9069fff22a7
- Reports/bug-beats-20261221/run.ps1  bf59fb3aa9af41ff957556e6e4517759fdb4a54bbc9b13587598d3437e859fa7
- Reports/bug-beats-20261221/dance.ps1  31017baa36c15698b78ace4e3d4e15d92bef621c5d4b149f016171e576ae1013
- Reports/bug-beats-20261221/verify.py  0f2094b86a2067334973a94ec7dc872b880a8009f4db644bad691ed3856d386c
- Reports/bug-beats-20261221/steps.png  edef74e2dcc6cb85671227891dadc267feddaea7d4af323f34c88ea498d58002
- Reports/bug-beats-20261221/preview.png  b19b20d34c7dbd79fd31d1b3af59bbf46ff6e4d880ed63a8aa2605b7e4d1c1af
- Reports/bug-beats-20261221/evidence.json  17e219f3a6c2c2a03783d01b9984728b74063ab3c38eec8b2d3d64e2d46042b1
