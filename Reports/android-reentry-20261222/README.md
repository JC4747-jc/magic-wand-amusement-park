# 2026-12-22 手势越界保护 Android 验证

基线 c09ea8cf672e42b0ff90b0a383963445dfecd2a2，候选 b8a28ca5e72f5edd4d3e24a6f65a2d25ce60c0d2，仅变更 ParkController.cs。移出允许范围后清除上次进入时间，越界时仍在捏合或握拳则需先张手。直接从近点移动至 27 厘米仍保留正常宽限。见[八组模拟回归](../park-reentry-20261222/README.md)与[双盆 CPU YOLO 回放](../reentry-live-20261222/README.md)。

## 构建和核对

candidate-input.json 的 SHA-256 为 acb8adc22d63ef0c7a25e53810241c04f99c7cf1030837ed40e47465671cf79c。在发布提交运行 `python Reports/android-reentry-20261222/verify_inputs.py HEAD` 复核 1860 项，其余编辑器文件在清单外。完整构建脚本依赖原机 Unity、隔离工程、上版包和缓存。

r4 六项预检通过。r16 原生编译启动前可用内存不足 6 GiB，保护生效并还原。r18 增加启动前等待，单并发完成 ARM64 编译。r9 生成类型库，r17 复用预检打包。最低可用内存采样分别为预检 3.648 GiB、编译 4.162 GiB、打包 3.745 GiB。隔离工程 1840 项还原。

83 个生成方法中只有 ParkController_ProcessMagicSample 方法体变化。核对距离窗口重置和张手要求、Build ID、ARM64 代码段、16 个动态库、474 个导出文件、15 个场景、三种着色器变体、CRC、对齐和 v2 签名。包内元数据 SHA-256 为 5a3f1bf820a7f7a97d82be321258126c02383a4bb827093398a9e034699914e8。

## 本地测试包

- acceptance.json SHA-256 为 1866d945f48aa074e7dcc1304c5e2dc90510cc2108aca3c456efa0d0b780e652
- android-reentry-20261222-r17/AllScenesValidation.apk SHA-256 为 275514b81a5e8fe3710c844d344005b68375def22a3569f10bf62a4b411c2da2
- PICO-275514b8.zip SHA-256 为 fde22eb1f499c868dbf5481552af73c4ae73e8dedf7f5d4378fcd1356d294840

压缩包含 APK、[真机步骤](PICO.txt)及参考画面。二进制未提交。PICO 真实手部输入、透视、实物定位和独立盲审仍待验证。
