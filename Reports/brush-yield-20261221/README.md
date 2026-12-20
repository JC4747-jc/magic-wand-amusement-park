# 点云花重聚与拨动分帧检查

父提交 508a8d8fbb4eb971171afeea372b326cead4ceb5。只改编辑器检查。保留第 10 阶段的识别请求保护，重聚完成后释放临时相机目标，等下一帧的手部采样再验证拨动。期间检查目标、花形、材质数量和状态。使用 BridgeStereoFusion、CPU 实时 YOLO、固定公开双目输入、模拟手势和头姿。两次分别收到 175 和 174 条回复，确认左右盆栽 ID、两组 A/B/C/D、2048 点恢复、超时重获及重新触发 B。最低可用内存采样 3.52 GiB。每次核对 1864 项输入，1840 项原文件还原。

| 版本 | 重聚检查 ms | 拨动检查 ms | 中间手采样与前次间隔 ms | 全程最大间隔 ms |
|---|---:|---:|---:|---:|
| 上版 r3 | 合计 131.41 | 同一帧 | 无 | 141.87 |
| 本版 r1 | 37.34 | 90.12 | 57.59 | 110.83 |
| 本版 r2 | 35.15 | 92.48 | 74.27 | 122.44 |

两次均在相邻帧完成两段检查。最大间隔均在第 6 条回包附近，仍需诊断。合计耗时接近，主要改善单次阻塞。不能据此判断实机帧率、真实手势或动态输入识别效果。未改 Android 运行时代码。

![上版与两次复测的花形、散开及拨动](compare.png)

已看对照图。每次对照 [上版 r3](../brush-readback-20261221/README.md) 全部 96 帧，透明度大于 50 的区域最小交并比为 0.795 和 0.925。compare.py baseline r1 r2 依赖本机原图及日志，复跑须保留原运行目录并使用新编号。

## SHA256

- Assets/Editor/CalibratedRoomMagicChainChecks.cs  6ed3621cb01e4c12e7faee08985b07357346f124cf2fb94b52514247eda7ddcb
- Reports/brush-yield-20261221/run.ps1  4c48ec003bdc24e65830dd54dc6b2f0c98eed7cd4ea04b418dc59a1db5de7d91
- Reports/brush-yield-20261221/verify.py  70745a54d21087f5aaee4d0c2751b9e0e9ff5ff414bcb1d79518252978431279
- Reports/brush-yield-20261221/live.py  46bcb10db1588d218db01058b500158ed9e224de90a550d7104864bdb76841cb
- Reports/brush-yield-20261221/compare.py  abf76abd2463fe63b04a6db5307d61b78841cbc4efb75ad9ba622ed28dcfab16
- Reports/brush-yield-20261221/compare.png  b7c4cbf34385654fc486791fcf442887c14343ed3298018dabf01a76cd095712
- Reports/brush-yield-20261221/r1-trace.txt  2653a2f34061bf6fc393e8986f99ba4b1a78e28a24bfcee759e614ee558fe32c
- Reports/brush-yield-20261221/r2-trace.txt  af242982aeb1103c364b5f17747742ca1c35eb2cc9e9e98f8e9b0a8390829da8
- Reports/brush-yield-20261221/r1-checks.json  5cd89ac93af0f6c16f2510b39db02fa6e6a3b79ca9fad6775786e51f83c81ed1
- Reports/brush-yield-20261221/r2-checks.json  0c543007e6658c40665921938882f566387eaf481bafa0f2c771ae065d14f228
- Reports/brush-yield-20261221/timing.json  5faaf5e1250e5e4b8907214eb260bda60ca34ff88bb84d6caa3416e657a1a29f
