# 植物预建 · Android 候选 bcb2d723

2026-12-22 +08。基线 b836b829b35c4b03ffd004b2e69cd139b7e51323，唯一运行时替换 Assets/Scripts/MagicMR/ParkController.cs，SHA-256 为 ef73adc5f32e48fbf030020060cccb83108ef02fc8aadc2b9ac7b5e906f37145。隔离构建以 ParkController.cs.txt 提供同一字节。可用 python Reports/android-plant-20261222/verify_inputs.py HEAD 独立比对发布提交与 1860 项构建输入。清单外的六组 Editor 测试及 meta 未打包。

实物植物模式在启动时准备一个隐藏实例，收到目标后复用。虚拟模式保持原流程。场景清理销毁未用实例。PC 测试见 [场景重入](../plant-reentry-20261222/README.md)。这是将开销移到启动阶段，尚未测量 PICO 帧率。

隔离工程依次执行 r4 前检、r16 单线程 ARM64、r9 类型库、r17 打包。r17 两个 Editor 构建脚本替换前检调用，verify.py 核对了替换内容和 r4 证据。原始日志与 APK 仅保留在本机。签名 v2、对齐、CRC、15 场景、474 个导出文件、16 个原生库、三类着色器检查通过。比对未剥离产物和包内 ARM64 代码段及 Build ID。原 45 个受检 IL2CPP 方法中仅 Clear 方法体变化，另核对 Start、PreparePlant、Create。隔离工程 1840 个文件已恢复。最低采样可用内存 3.94 GiB。

APK SHA-256 为 bcb2d72333639a11f3696302f3d88bd2778f4c5979e3250920523ac748080609。acceptance.json SHA-256 为 d898e66f80eef9403dd670ffc31287b24f77f42f613b263bba3fa403cddec9d7。完整复查依赖本地 r4、r9、r16、r17、Unity 导出及前版包。待 PICO 真实双目、手势、重入与人工画面验收。
