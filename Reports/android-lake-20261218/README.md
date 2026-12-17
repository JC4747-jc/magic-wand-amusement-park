# Android 全场景验证包 · 透视出租屋

来自 mr/jc 52b0e2c90f0d9f8f9f5bb234f8e6d863c1ef48dd。Unity 6000.0.33f1，包名 com.yn.picmagicmr.validation。2026-12-18 02:18 +08 构建，签名证书摘要与前一验证包一致。仅供验证。ADB 无设备，未安装，未验收 PICO 的透视、手势、双眼定位或帧率。没有新增模型训练。

本地 android-lake-20261218-v3-v2/AllScenesValidation.apk，79,828,355 字节，SHA256 114d277219ec890f180002b77d72f66a6dfeb70f4a9a69ea35918db8fbde12b0。遵循仓库 *.apk 忽略规则。candidate-input.json 为打包前快照，结果见 [acceptance.json](acceptance.json) 与 [直接读包结果](packed.json)。

## 核验

- 核对 1,854 项输入与上次 Bridge 回放一致。基础检出 aa8cbe11，5 个动画文件原始字节匹配目标提交。15 个场景含规定的 14 个，BridgeStereoFusion 排首。场景检查无缺脚本和空材质槽，立体集成和 F2G 姿态检查通过。
- 资源清单绑定本次 APK 哈希，40 项必需源资源检查通过。按 8 份 .meta 的 GUID 从 APK 直接读取水母模型、材质、预制体、湖景、粒子和相关着色器。核对 IL2CPP 元数据标记、16 个 ARM64 库、签名、CRC 和 zipalign -c 4。无法据此证明运行时画面。
- 可用 Python 3.12 在此目录运行 `python verify_package.py <APK路径> <源码根目录>`，复核包摘要、CRC、场景、GUID 和元数据。签名与对齐另由 Android SDK 34.0.0 检查，结果见验收文件。
- 首次同进程构建采样可用内存 2.351 GiB，触发 3 GiB 保护，保留生成文件并恢复 XR 及项目设置。随后分离 IL2CPP，v2 生成包 87e21ed3… 缺 BuildReport 资源明细，隔离弃用。保留 73,906,854 字节 PlayerDataCache 后重新打包，取得完整回执。离线与最终打包最低采样可用内存各为 3.801、3.20 GiB，单并发。复原 39 项临时差异和 Unity 改动的项目设置，隔离工程 1,840 个原文件逐一匹配。失败与成功日志保存在本地同名报告目录下各运行子目录。

## SHA256

- Reports/android-lake-20261218/acceptance.json  59aa15b643261105fb7cd4d146ef6f036145b6e928ae3f64c39074e7e0353fdf
- Reports/android-lake-20261218/candidate-input.json  af5f686e9e6d3b91ae17fac82d304dc3e8afd84d2899c6ee2fe36623454b21bd
- Reports/android-lake-20261218/packed.json  e53bf3fc1ee9b90db07f97ee0133b6e72b49e67e13baae1da68703a554b70ad5
- Reports/android-lake-20261218/verify_package.py  52159b1e74bdb06879085e9b5853dd43fe284db09ab13b263c8a8d7c8733f766
- Reports/android-lake-20261218/android-lake-20261218-v3-v2/apk-structure.json  42660ee13de465c740168febd4a3e8f46abcd02867893089d50cd2eb1c4bf2fe
