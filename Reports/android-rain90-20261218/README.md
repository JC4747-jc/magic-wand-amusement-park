# Android 全场景验证包 · 窗角、掌心转场和糖果雨

mr/jc b27ae12c24a4adde118d0d765801372075adfd42，Unity 6000.0.33f1。2026-12-18 05:14 +08 本地 android-rain90-20261218-v7/AllScenesValidation.apk，79,829,227 字节，包名 com.yn.picmagicmr.validation。SHA256 b8856765225513cc55402ec6d233d7941a4b01f3bf632a608130d4d7e3999877。遵循仓库 APK 忽略配置，仓库提供验证材料。ADB 未枚举到设备，未安装或验证 PICO。

[构建结果](acceptance.json) · [直接读包](packed.json) · [动画回放](../rain90-20261218/README.md) · [捏合测试](../pinch-20261218/README.md)

- 1,854 项打包输入逐项匹配本次 Bridge 回放生产部分。candidate-input 中 prior 指 11/23 原始包，与其差 8 个运行时文件。对照 12/18 02:18 的 52b0e2c9 包，变化为 ParkActor、ParkController、ParkFeedbackMeshes、RoomPhotoTransfer 四份脚本，原始字节对应提交。Editor 测试单独排除。
- 15 个场景，BridgeStereoFusion 第一。Editor 乐园共享回归、立体集成与 F2G 姿态检查通过。BuildReport 核对 40 份所需资产。直接按 GUID 复读水母、粒子、天鹅湖等 8 项，IL2CPP 元数据含 PoseCandy、WrappedCandy、waitForPinchRelease 等 9 个标记。CRC、签名证书、zipalign 4、16 个 ARM64 库通过。可用 Python 3.12 运行 verify_package.py <APK路径> <源码根目录> 复核摘要、CRC、场景、GUID 和元数据。不能由静态结果推断头显动画和手势效果。
- 本地 v1 触发 3 GiB 保护，v2/v3 需要更新 UnityLinker 依赖，v4 发现路径分隔符问题。规范化工程目录并复核生成图后 v5 单独执行 IL2CPP 成功，但增量包缺资源清单，已隔离。保留缓存后 v6 在 Gradle 触发内存保护。v7.ps1 单并发，限本次 Java 堆 768 MiB，串行 GC，完整打包成功。v5 离线及 v7 打包最低采样可用内存 3.71、3.064 GiB。原始回执在本地同名子目录。复原 40 项临时差异及 Unity 对设置的改动，原工程 1,840 个文件哈希均匹配。

## SHA256

- Reports/android-rain90-20261218/acceptance.json  c3275560e27685bf7021bc1d3f47ccc9910a4acd67c25937c6611a11f092fe24
- Reports/android-rain90-20261218/packed.json  51008bf0710ecc3fdd126708992c2de0da1aa54dd52bff2d08f2945d765fc321
- Reports/android-rain90-20261218/candidate-input.json  5513c0575af57aefaa390a8df1aa7d5121610daca8cc879545717499953ab8b1
- Reports/android-rain90-20261218/verify_package.py  52159b1e74bdb06879085e9b5853dd43fe284db09ab13b263c8a8d7c8733f766
