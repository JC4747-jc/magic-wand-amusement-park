# Android 候选 c90c0d9d

2026-12-23T15:14:11.979529+08:00 · mr/jc b0d6c9991126beddcdced904d7d63033082ca77f · 源码与 8bdae0d9 相同。未推送二进制。

- r9 类型库成功。r18 的子系统临时目录缺失，r20 缺 InputSystemLink.xml。r21 由 Unity 重新生成临时文件。r22 生成 C++ 后要求刷新 DAG。r23 编译 ARM64 成功但 BuildReport 缺打包资产来源，12a153cf 包作废。r24 用 pack24.py 保留旧包与 PlayerDataCache，重打包通过。不要重跑历史脚本覆盖回执。
- 本地测试包 `AllScenesValidation.apk` SHA256 c90c0d9d38bdac6daa0057f3e80c559fe51445ca23a5ac20d9f47172ba864fc6，80307260 字节。verify24.py 哈希 9c03ceeea598fca56c3c1afdd57ea0d59a0db4d40b29aa25b151232bf5238241。acceptance.json 哈希 1958cd7f90b37f44cd1566b01c178c082ae1a952bec2ddd63e1f22e7364199cd，native.json 哈希 3daa5ee7e889a083a1bc759c6d264c7265ea9e917913f730b8736a1fb6f36f05。
- 1860 项源码清单和构建回执一致。六项编辑器检查、v2 签名、对齐、CRC、42 项指定资产、474 个 Gradle 数据文件、16 个 ARM64 库条目、IL2CPP 机器码段比对、86 项方法静态核对通过。ShowMore 和 SpansTwoPots 元数据存在。15 个场景含 ForestBlockout，首场景 BridgeStereoFusion。未将文件存在计为场景运行验收。
- 隔离工程 1840 文件按基线复核。无 ADB 设备，未安装、未验真实手势及 32 项效果。三份盲审待回执。下一步见 [测试包及回传说明](../../pico-c90c0d9d/README.md)。

