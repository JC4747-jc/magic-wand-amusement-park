# 植物联调截图与模拟手部采样间隔

父提交 5927e0061d66caeaed1cd2ff9224745da4e68cf6。仅调整编辑器检查。三次均从 BridgeStereoFusion 进入植物，用同一公开校准图重复在线 CPU YOLO 推理，双盆栽和模拟手势，分别 175、175、173 条回包。核对 1858 项原始输入和 6 项测试文件、双目标 ID、动作顺序、超时重获及 1840 项还原。最低可用内存采样 3.67 GiB。Unity 启动日志出现授权客户端校验和令牌提示，检查正常退出。

逐帧 ReadPixels 改为保留最多 96 个 320×320 GPU 裁切块，检查结束后读回并释放。原始像素约 37.5 MiB，不含驱动和贴图池开销。无复制支持或设置 MAGICMR_SYNC_CROP=1 时同步读。计时含花形运动检查及截图，不含最终 PNG 编码与延后读取。r1 对照同步读取也省去了旧版 Apply。

| 组别 | 立方体检查 ms | 圆环 ms | 花形含拨动 ms | 最大手采样间隔 ms |
|---|---:|---:|---:|---:|
| r1 同步 | 82.2 | 95.3 | 250.6 | 328.1 |
| r3 延后 | 48.8 | 35.6 | 131.4 | 141.9 |

r2 多翻转一次纵坐标，brush-00 仅顶部 12 行有内容，已排除。r3 修正后与 r1 逐帧比较 96 张，alpha 超过 50 的区域交并比均大于 0.75，花盆位置与覆盖量检查通过。已查看对比和 r2 错位图。报告脚本依赖本地原始帧与运行号，verify.py 可还原 r1、r2 的测试代码差异。

![上排同步，下排延后，依次是花形、散开、手拨](compare.png)

两次最长间隔均紧接花形 56 帧检查，剩余间隔仍超过 100 ms。每版一次有效采样，无法区分全部耗时来源，未测 PICO、实手或动态输入，不据此推断设备帧率。

## SHA256

- Assets/Editor/CalibratedRoomMagicChainChecks.cs  7620670e837dff1a90e2a9bee56eca73c64bb77d5c934531c62c9589450f5903
- Reports/brush-readback-20261221/run.ps1  20aab864cb8f0e0dbefd670802d576a385f76bdd2c770a9bc28c5dcd0cb8e59c
- Reports/brush-readback-20261221/verify.py  cc76c62d8d191c722a651a499e9346e5ae6cd3cea4d545dd20fff60fb53cf0ab
- Reports/brush-readback-20261221/live.py  da732ec31b499c60a84655f368765290082943224416fb68de462b43b4eecf60
- Reports/brush-readback-20261221/compare.py  6b8dbd3e90bca911810cd53f224f5ab26876fdf42ddf1263c2a54c2d65296a69
- Reports/brush-readback-20261221/compare.png  8bd6a465a1a22cb4b7522ece18ceed1179a55d85ccdfbfef9f037c00c2cadbde
- Reports/brush-readback-20261221/r1-trace.txt  8a9cea1d30ddc21258c13b6b9f2cc796a78f05779b5496925753cc7100b52968
- Reports/brush-readback-20261221/r3-trace.txt  60f9847394e2ab8cec9da2d8194b8f8040e792f9960668c1fb5ca369995ecea1
- Reports/brush-readback-20261221/r1-checks.json  9f008e4d06dbfdd9cb7f945bb487b08c42bc15c8ea58faca3f8ad678a2ba4dd8
- Reports/brush-readback-20261221/r2-checks.json  079730dfe6c30d411b6167b132e39c63b043cdf47d1d06f8099ad56b7ee14281
- Reports/brush-readback-20261221/r3-checks.json  03cc76d74b9eb991537514a93649bf2bceb8bf9058386291528de73a07e4cf78
- Reports/brush-readback-20261221/timing.json  ac3d053019a292b1ddb4d8448e62b6606fb1d4b3f41423b723e45674c9e6236b
