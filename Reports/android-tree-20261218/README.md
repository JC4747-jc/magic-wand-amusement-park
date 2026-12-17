# Android 全场景验证包 · 四季树和共享菜单

2026-12-18 05:39 +08，Unity 6000.0.33f1。运行时来自 mr/jc b2c9b0db6434827c4fe6aa74d7c1b72bd11ea875。本提交更新 Editor 回归预期，逐一核对 24 片叶子的几何形状，保留冬季零片检查。普通四季树秋季使用银杏叶，特殊树春季使用花瓣。前版仅检查第一片且拒绝银杏叶，v1 因此失败。

本地 android-tree-20261218-v4/AllScenesValidation.apk，79,834,255 字节，SHA256 4537f7140dbf89d7b85e6e3afb80b78cbccc5a4cfc0edc13fca9525c16fe92fd。APK 按项目忽略规则留在本机。ADB 未发现设备，未做 PICO 验收。

- [输入清单](candidate-input.json) 中的 prior 对应 11 月 23 日包。与上版雨景包的 4 项差异列于 [验收记录](acceptance.json)，包括 3 份运行时脚本及 1 份 Editor 回归。仓库根目录运行 Python 3.12 的 verify_inputs.py 加本提交 SHA 可逐一核对 1,854 项 Git 原始字节，另有 6 份 Editor 测试及其 meta 未参与打包。
- [结构检查](structure.json) 覆盖 15 场景、42 项必需资源记录、签名及 CRC。另核对证书、zipalign 4、16 个 ARM64 库。运行 verify_package.py 加 APK 路径及 Unity 工程目录可复核 [包内数据](packed.json)，含 BridgeStereoFusion 首场景、8 个 GUID 与 12 个元数据标记，包括 PositionTreeStatus、Ginkgo 和 treeGustUntil。动画见 [树回放](../tree-entry-20261218/README.md)。
- 本地 v2 回归通过后准备阶段触发 3 GiB 保护，最低采样 2.90 GiB。复原后绑定本次生成图，v3 单独执行 IL2CPP，v4 保留旧 PlayerDataCache 后单并发打包，Java 堆 768 MiB。后两阶段最低采样可用内存分别为 3.673 和 3.177 GiB。40 项临时差异和项目设置已复原，1,840 项哈希一致。

## SHA256

- Assets/Editor/ParkRegressionChecks.cs  0363a67b4b75c86233bdcb52cf5acca892a3f21f363fb199614a39ee29088164
- Reports/android-tree-20261218/acceptance.json  3e31c68d750277fc75e53c58937b4f512c3778ecf60debe62ab11d2ea91b7d5b
- Reports/android-tree-20261218/candidate-input.json  692dbc20d7f56172235cef2a6066efc4f6f74b180e877a9ab718003951f6f2b0
- Reports/android-tree-20261218/packed.json  29365b6d8d4f1ba1ce14349719211d71e76a351aeb60ec6f9b6a3378491517a6
- Reports/android-tree-20261218/structure.json  79febbaf24932eafb251995756869205ea796d7bb545bd7713d9043183e750f2
- Reports/android-tree-20261218/verify_inputs.py  3dee537ff6758d9eeeea9fd6b8ed705a4293571c674612e3883c13b132779338
- Reports/android-tree-20261218/verify_package.py  4f08c990a18cf1f9b64f2b66dfb9ecba8f647749bf10c3414da3c9efafca5bba
