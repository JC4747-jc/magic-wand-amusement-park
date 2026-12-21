# 植物预建候选的场景卸载与 Android 托管检查

2026-12-22 01:05 +08，来源 c450a8f1f6d109ea28ac109e927463c1974fe486。控制器候选 SHA256 为 ef73adc5f32e48fbf030020060cccb83108ef02fc8aadc2b9ac7b5e906f37145，与上次生命周期检查一致。只在隔离工程加入卸载测试，生产文件和现有 APK 未变。

Unity 编辑器从 BridgeStereoFusion 进入 ParkPlant，经本机 TCP CPU YOLO、重复公开双目图及模拟头手完成两套四手势、目标过期及恢复。173 帧全部确认。第一帧收到回包至定位日志 16.7 ms，首次预建 38.815 ms，第二次入场预建 5.346 ms。最低可用 RAM 采样 3.766 GiB。

- 通过单场景异步加载进入 ParkRoom，核实旧场景已卸载、两盆已识别植物及旧控制器和接收器销毁。
- 重新进入 ParkPlant，确认预建对象隐藏、跟踪数量为零且无旧选择。
- 再次进入 ParkRoom，确认未使用的隐藏对象、旧控制器和接收器均销毁，并搜索包含非激活对象在内的植物残留。未验证重入后再次识别、长期内存变化或头显操作。

Android 配置下 Unity Roslyn 编译 MagicMR 80 项和 Application 60 项源码。应用引用本次 MagicMR.ref.dll，核对两份托管 DLL 哈希。未执行此次候选的 IL2CPP、APK 或 PICO 验收。

在项目根目录运行 generate.py，按 warm-checks.json 的哈希重建候选文本。compile.ps1 使用 -Profile Android，按 MagicMR、Application 顺序指定 -Target。live.py warm 与 verify.py warm 依赖原工作站、Unity 缓存、隔离工程和本机服务。原始编译清单保留在本机 Android 和 Android-Application 子目录。warm-checks.json SHA256 为 282a343df7277aa9be558635c6902d61e152e3435984c4ea954681fe12f097b6。
