# Android 动画候选包 · 湖景、水母、石像与青铜兽

2026-12-20，来源 mr/jc 666689e8d1fe64e6535a8cfedfc30a856faa9fd0，Unity 6000.0.33f1，com.yn.picmagicmr.validation。本机 android-tide-20261220-r9/AllScenesValidation.apk，80,002,208 字节，SHA256 c611d223477bdc72385750c5c4573ddf5ce1b34ef64c32705077b05dee7b26c6。ADB 无设备，未安装，未验 PICO。

相对 android-stars 七项构建输入变化。仓库根运行 python Reports/android-tide-20261220/verify_inputs.py 666689e8 核对 1858 项原始 Git 文件，另列排除的桌面测试。verify.py android-tide-20261220-r9 依赖本机工程、两版 APK、原始日志与 before.json。已核对 1840 项工程文件恢复。APK v2 签名、CRC、对齐、15 场景顺序和 BridgeStereoFusion 入口、16 个 ARM64 库、11 个 IL2CPP 方法体通过。原生目标与包内 libil2cpp.so GNU Build ID 均为 b59fd476129c323eba7d1e39eedde76bc4eb30d4。15 个重点 GUID 中仅水母着色器发生变化。

Unity 构建在 r1、r2、r5、r9 及分段编译 r6 触发 3 GiB 主机内存保护。r2 和 r5 生成的依赖图分别经 r7 和 r8 离线单任务编译验证。r9 完成 Gradle 工程导出后在 assembleRelease 期间停止。退出 Unity 后，offline.ps1 在同份导出上以单工作线程和 512 MiB Java 堆独立运行，最低采样可用 5.394 GiB。474 个 assets/bin/Data 文件逐项比对通过。缺少 Unity 最终 BuildReport，无法核实其完整来源资产清单。acceptance.json 仅记录候选包检查。完整 Unity 构建需更多内存余量后另行验证。

脚本保留各阶段最后一次参数，run r2，split r8，pack r9。仅用于配套 checkout、指定 D 盘工程和已有图哈希，日志目录不能覆盖。各 Unity 阶段后 restore -RunId 对应目录名。离线 Gradle 的新 APK 与上版分开保存。

## SHA256

- Reports/android-tide-20261220/verify_inputs.py  39d835b1f121226b9f2e86f62bbb67baf80ac373779ede6a9a9c785bc8a9d6a3
- Reports/android-tide-20261220/verify.py  77c0084f583bc4b11f9b5d622902ffdce1728b130323b71a86d9b22fa291378b
- Reports/android-tide-20261220/run.ps1  1b7af602edefbd75eb26c4b4c635ad5f03db8b73eaf23ab03f9e3816fe48fdb9
- Reports/android-tide-20261220/split.ps1  7ca623c51103025f260bf1797b166164508793ab18194528edb56f0cacef91f1
- Reports/android-tide-20261220/pack.ps1  09655efb9b9228f9534937e4ed43108edae4becd22c9bfc7c2cf3e24156f2445
- Reports/android-tide-20261220/restore.ps1  cac226f543ec04b297d4e5505934c5bfd22d3b14f71cc8b9b73bb201c84af0d3
- Reports/android-tide-20261220/offline.ps1  a983b550f49633a46e1db53c2359758a6b720cb73b9642025ff20066228f4cb4
- Reports/android-tide-20261220/candidate-input.json  6ca3b4e5d0c49d21edf14d26743de0ab033eb8627f9f448917a60c01281c6259
- Reports/android-tide-20261220/acceptance.json  1ef619d07f2b014f4395fc0742075c15149efe2960cf94c08cdf6df45e852a96
