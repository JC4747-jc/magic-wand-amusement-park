# Android 跟踪状态与遮挡恢复候选 660705fa

2026-12-22 从 mr/jc 的 1f890086287061bc3df577945b7ef24741c95561 构建。相对 0b89c666c5077f4164a4cc539769b630040c8997 的 1860 项输入仅 ParkSharedInterface.cs 和 ParkStereoReceiver.cs 变化。未改动画。候选阶段显示 Candidates，锁定后显示 Tracked。发现模式选择超时清空旧目标，需重新选择。

- candidate-input.json SHA256 10327eb3b4974735daa66240402e9ff938556d05363ffe984b5023f79e1ab3f4
- acceptance.json SHA256 0ff3ba323aea641b16878364bb5fa518fa306b7ca79a266e0ad2ab994719daca
- APK SHA256 660705fa58b4074d72ff73d5fb6ceb6ae15505d4d019fc3f95c6bbdcfbc74ee4
- 本地 PICO-660705fa-kit.zip SHA256 0e33932250b29da553cff9bc8b6b57237b18192b49007490b62cece916c6debc

r4 生成代码，r9 核对数据库，r18 编译原生库，r19 打包并恢复。verify.py 核对原生方法、元数据、15 个场景条目、签名 v2、对齐与 CRC。r19 可用内存采样最低 3.596 GiB。kit.py 离线模拟导出 28+4 通过，压缩包四项逐文件校验通过。仓库只保存报告和测试材料，APK 与 ZIP 留在本地。

Virtual Test 离线查看动画与手势。Entry 连接电脑 YOLO 验证长遮挡释放和重选。分步回放见 ../discovery-release-7a16cfe7/，仍需实时长遮挡、PICO 透视和实物测试，未作真机验收。
