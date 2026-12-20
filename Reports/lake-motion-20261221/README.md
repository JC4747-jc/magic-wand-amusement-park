# 雪山天鹅湖展开和倒影

2026-12-21，来源 mr/jc 2ea9bfb880c8b5acd25ccc225d757b32c4019185。最近特写取景调整后首次复测离线动画，运行时代码未变。BridgeStereoFusion → ParkRoom 使用原 TCP 回放固定双目素材的既有 PICF 结果，模拟头姿与手势。未运行实时 YOLO，未在 PICO 或 Android 验收。

[掌心到墙面](flight.apng) 1.90 秒，20 Hz，38 次采样。相同画面合并后 35 帧。 [水波特写](water.apng) 3 秒，12 Hz，36 帧。两者都是固定步进的透明 Unity 渲染，逐采样解码像素一致。预览会从头重播，3 秒片段只截取部分周期。浏览器可打开 APNG。已看掌心、聚拢、展开、完成、侧视与水波代表帧。

- 运行 run.ps1 的 room r1 与 verify.py room r1。核对 1864 项输入、147 项夹具和 1840 项恢复，采样最低可用 RAM 4.38 GiB。手掌移动 15.39 厘米，稳定段误差最大 1.16 毫米以内，缺失 6 个样本时保持位置，释放后停止跟手。见 trace.txt。
- 8 个开启阶段中 alpha 大于 127 的像素从 8180 递增到 250367。第 31 至 37 帧单独渲染湖面，正侧视面积均递增，飞行与水波取景都留有透明边。
- 36 帧逐帧检查固定区域。两只天鹅取样区 RGB 通道极差最高 1，山体取样区为 0。水面每对相邻帧平均绝对变化最小 1.096 级（四舍五入）。独立比较相位 0 和 2π 的全图 RGBA，最大差 1/255。局部取样无法覆盖所有轮廓，离线步进不衡量设备帧率。见 checks.json。

## SHA256

- Reports/lake-motion-20261221/run.ps1  032b636d1c67a6a66454f16fcc1278b97bb63ae7e8f7a880194e944a131b8fa2
- Reports/lake-motion-20261221/verify.py  6ae911f7484d2521c02088b00b77786b13e05c70037f466f76dbaec8ed659474
- Reports/lake-motion-20261221/checks.json  14f9ff92c5692b4ca5c3357d1eec90e2e1ff98467e5d61e296cccd5755c2d663
- Reports/lake-motion-20261221/trace.txt  b6a7d725eed2f90674f0af1f1ee28eb0b7cbe49f80e451452a1797c89a199d7c
- Reports/lake-motion-20261221/result.txt  dc9900dea3b6ba535582b9640c6de02b96e6b1867b971d7a497cbbe0f33b35a2
- Reports/lake-motion-20261221/flight.apng  ece11874bc1b3dc160cb6bac990ed8f054302de0b06615a0f42f392ee6c68915
- Reports/lake-motion-20261221/water.apng  4c52317360cae7f94b22353bec10b0a732d7e820cd5d8d80ff9f454df2cfeae6
- Reports/lake-motion-20261221/flight-32.png  7efee35134dd852e4e7b8c2ee1e461a985ba99138ae438c726ff342fccc91902
- Reports/lake-motion-20261221/side-34.png  812c17c9dcf03dfaac8597c87588d3c427a7a3eb4f7eacc674e0f1b9572e816f
- Reports/lake-motion-20261221/ripple-0.png  7c668484a5b57dd8d8b2cd496213b4c224aca1833a1d018f0177f53d8ea05d2a
