# Android 动画验证包 · 梦泡、爱心与目标恢复

2026-12-20 04:09 +08，来源 mr/jc 3620071f14e3987ed58bd98bc38e7bb9963d2249，Unity 6000.0.33f1，com.yn.picmagicmr.validation。本机 android-stars-20261220-r5/AllScenesValidation.apk 共 79,988,504 字节，SHA256 ae4f0e04549e25d94752cbd4d8f1552185eba69d589f02e82c9c49d05589afff。ADB 未列设备，未安装、未验证 PICO 画面与性能。桌面效果见[宠物梦泡](../pet-stars-20261220/README.md)。

仓库根运行 python Reports/android-stars-20261220/verify_inputs.py 3620071f 可对照 1858 项 Git 输入。较 [上版](../android-lake-20261220/README.md) 变更 ParkActor、ParkController 及编辑器 HciBugOutcomeChecks。编辑器测试不作为运行时效果证据。

隔离工程使用 checkoutBase 对应检出及 overlayPaths，参数 -Checkout 路径 -Build -Run。run r1 准备依赖图，split r2 旧图哈希检查拒绝启动，核对 r1 日志与新图后 split r6 单独编译 686 个节点，94 项更新。pack r5 完成打包。r1 和 r5 后使用 restore -RunId 对应目录名，before.json 沿用本地 android-lake-20261220 基线。1840 项文件全部还原。三阶段最低采样可用内存依次为 3.061、3.311、3.358 GiB，最高采样磁盘增量 619.24 MiB。采样不代表连续峰值。

verify.py android-stars-20261220-r5 依赖本机阶段日志、生成代码、原生库和两包。签名、CRC、对齐、15 场景顺序、BridgeStereoFusion 入口、16 个 ARM64 库通过。15 项 GUID 资产未变。核对 IL2CPP 梦泡、爱心、昆虫、失跟恢复与湖景方法体，编译目标和 APK 内 libil2cpp.so 的 GNU Build ID 同为 213168ec968bae2ba460daaca4653bd4891ec162，与上版不同。

## SHA256

- Reports/android-stars-20261220/candidate-input.json  8015b59efbfc0f103ec808481215936a89640d8bf8c4c1b9b2646691bb2eadd5
- Reports/android-stars-20261220/run.ps1  84eb35850f07a16f6abf841a61fede546334a63edffed30a26ce21ef7572ce0a
- Reports/android-stars-20261220/split.ps1  3df462221ea6838f47ea397b19666f250d8badefa98c8aabd07ab2e8387d60c9
- Reports/android-stars-20261220/pack.ps1  90fe12ef0e88f17c3462c3581ae6dcc425cc621a434ec2f7156e1466738b5331
- Reports/android-stars-20261220/restore.ps1  3c449bbbe1779c1d8a954388a412ff5383f8620821a7c198b879c269a1665d43
- Reports/android-stars-20261220/verify_inputs.py  39d835b1f121226b9f2e86f62bbb67baf80ac373779ede6a9a9c785bc8a9d6a3
- Reports/android-stars-20261220/verify.py  fbdaf585be63f67bc05ecb7ed411bae379e72892bc6518985a82eaaf0a0fd2ef
- Reports/android-stars-20261220/acceptance.json  6aa5c0b7955f14e8d5c8f416d65fbdef009964d8f0574faefff27487e4705217
