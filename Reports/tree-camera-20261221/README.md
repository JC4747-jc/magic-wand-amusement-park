# 四季树主相机与特写分层

2026-12-21，父提交 e1c680ab3770e9722674e38faf6570921fa3f873。对照[旧特写](../palm-swipe-20261221/season1-chain-autumn.png)，遮挡来自审查相机看到世界空间菜单。ParkSharedInterface 创建的画布和子项统一到 UI 层，主相机保留菜单、识别预览和提示，特写相机排除 UI。仅缩短 MITI360 的重复状态字样，保留研究用途提示和定位原文。

Unity r1 在 BridgeStereoFusion → ParkTree 使用 MITI360 固定双目图、研究权重与模拟手，收到 255 条识别回包。检查菜单选择、失跟后预览恢复、连续横挥、换季与撤销。春、秋、撤销回夏三次主相机投影均为 60° 方形视口，树根中心与菜单右缘横向相隔约 26 像素。已逐张查看[秋季主相机](season1-main-chain-autumn.png)、[秋季特写](season1-chain-autumn.png)、[夏季主相机](season1-main-chain-summer.png)、[夏季特写](season1-chain-summer.png)。两张主图菜单色范围各 62406 像素，特写均为零。青色方块是 ParkActor 的选中角标，仍保留。此检查只覆盖指定姿态与视口。

隔离工作区已恢复。Unity 资源采样最低可用内存 3.52 GiB。完整记录在 D:/MagicMRSourceCandidate/20261120/.codex-tmp/miti360-hci-season-tree-camera-20261221-season-r1。其他场景、不同头部姿态、Android 与 PICO 双眼 UI 可见性尚待验证。

## SHA256

- Assets/Scripts/Perception/ParkSharedInterface.cs  205b1f3a1b20fbe029856a0df8c86a01f90f70b1f2c546daf887b562ce82ae81
- Reports/tree-camera-20261221/live.py  90219af51e07b3df80111a5e371e12e7a9b81f4a8b9dc1c0ae868afeeddfe2ed
- Reports/tree-camera-20261221/run.ps1  952e81370ad46facffc55010651360914b708b493eeba6a816f752561dc0b6d7
- Reports/tree-camera-20261221/TreeLive.cs.txt  63529a8cfbcdcf8792b5d687deb6e2cc754e9674d94e758f6d1da556efb29a99
- Reports/tree-camera-20261221/winter.cs  b647738346b10fce2463ec8e7fd9d24c0aeb3cb30d8c6a6b19ec6167a4302472
- Reports/tree-camera-20261221/verify.py  2fb6b5d4e3eb889b26bd8581f6158ca5f13349ee5eac0ec20bf82573978d2048
- Reports/tree-camera-20261221/evidence.json  d22070f66d1dfde00bf4f1b43bc80b83b1c2003adf8f4ba27f0186abf380631d
- Reports/tree-camera-20261221/season1-result.txt  ee2c61ff7c621a8c899ec7660ec40818c08350aba1e648601ed1b82b088c98ac
- Reports/tree-camera-20261221/season1-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
- Reports/tree-camera-20261221/season1-palm.txt  2e54bfabf37305bb15b3e7562aa43606a93897cac086b574b90db748a6f99931
- Reports/tree-camera-20261221/season1-stroke.txt  be221b414cd1c1371591047d23f9559fd9deee4b1f2af03025cd9d9e39051990
- Reports/tree-camera-20261221/season1-chain.txt  54904e7f376821ada33317ba370d3cd7426d6c27cd23e76b763977dd92fd6c92
- Reports/tree-camera-20261221/season1-chain-autumn.png  5d3d4d569f0fa8eb924a500b84b3d729967da126ceff07855cecb0d294ee1392
- Reports/tree-camera-20261221/season1-chain-summer.png  a34cde4267e8536bd3cf162d26ad9d3278332725ff04601f7450d606f6f2ed85
- Reports/tree-camera-20261221/season1-main-chain-autumn.png  e5ba8daee932e7629207f8842ab9198c5048aa17c82f362d72ee563c1da03d80
- Reports/tree-camera-20261221/season1-main-chain-summer.png  e302c6b3c1dfff359559ed0266a61b0192a83b9154d8addeaa3bcb82343672f3
- Reports/tree-camera-20261221/season1-projection.txt  96b84d4b34e578ec02b5cb1e878ee224f6d60188795b3241bb1b4dcb1313106e
- Reports/tree-camera-20261221/season1-gesture-timing.txt  9ca796caaf5ede71f708f8ed4e7c6679b1f737850254e6a7d64cf3f30293f5cd
- Reports/tree-camera-20261221/season1-focus.txt  60f2978097c83f3773f7d131908af07c8c1178d8f63a93706b8814aaf8605d54
- Reports/tree-camera-20261221/season1-foliage.txt  d77b4e6de03be9ac13aff5cbded5a149fe38ee4efd58e52e5d5592783a35bfb6
- Reports/tree-camera-20261221/season1-gust-motion.txt  dc733c13cc23e6799d5d6fd88c5233005b3d07c64f15bb1566c2609e106cd611
- Reports/tree-camera-20261221/season1-winter-gust.txt  2a6519d92d64d0312179c19fc127fb78740d4e2fecc45f37d56dfbfd745ea405
- Reports/tree-camera-20261221/season1-early.txt  b430489815edcde24cd7337dfaabf178dfd2d5d3223aa346eb50b4169a296cce
