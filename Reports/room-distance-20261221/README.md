# 出租屋糖果雨与水母联动

2026-12-21。生产输入对应 6e52c5c4fb6bc5ba795e995ce3d6eb8a6f407d79，逐项对照 1858 个文件及 6 项测试输入。BridgeStereoFusion 实际发送 PICF，使用固定教室双目样本、真实 CPU YOLO、模拟手与头姿，未连接 PICO。5 项路由测试通过。329 次有效回包，17 次动作顺序符合预期。确认前阻止 D，复施期间保留糖果，撤销后清空，重新触发后恢复。测试了聚集和释放阶段断手、重新跟踪、超时清除与同目标重选。隔离工程 1840 项还原，采样可用内存最低 3.45 GiB。

[主相机局部动画](candy.gif) 使用实际采样间隔近似播放，黑色代表透视区。32 帧解码共 2.55 秒。已查看场景拼图、调整裁切后的四帧与 GIF 第 21 帧。糖果和水母分区可见，地面特效在局部预览下缘有裁切。

![四个时点](comparison.png)

首轮采样首次可见在 0.419 秒，按下降距离回跳统计 21 次循环。1.2 秒后宽度至少 3 cm 的糖果中心最小间距 9.77 像素（640 方图），中心间距不等于轮廓无交叠。见 rain.json 和 room-r1-checks.json。固定图不能代表实景泛化、头显透视或跟手延迟。旧 Android 包不含本次测试的握拳和粒子尺寸变更。

## SHA256

- Reports/room-distance-20261221/run.ps1  e97446f062aadb8991d82eb36741bd4ca80e5742f62ff3515483bf371b6e0b8c
- Reports/room-distance-20261221/live.py  c767238635a0a26a341c6ab6c70583f178edc0d5e3c5ae9ced9a75cac6e35a18
- Reports/room-distance-20261221/verify.py  0a23fb1263149277b296280d0f485ee82fbdcaf6f76567f4821390594a720e47
- Reports/room-distance-20261221/rain.py  941c96732c0b595fc6a7c450ffa10556fc56150fbc66b0df9aad20aa82ed9599
- Reports/room-distance-20261221/rain.json  fc2095b8218f7b6625fdf464af0359d5a2ac650e1cdffcd7d5ee549d995445c7
- Reports/room-distance-20261221/room-r1-checks.json  29640fe9aec114c5ec037c82d6d94e2d3dd293b6f7378d230408a13da9ff13ea
- Reports/room-distance-20261221/room-r1-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-distance-20261221/room-r1-trace.txt  db4f8b6d626a2b7358236e46b1535529e26581050b54fe399b389ad21ce63d43
- Reports/room-distance-20261221/comparison.png  c3bcb0662c20caf699e973a9a2895e46ed650ed5008f3e1b98c4d35e4f21a8d8
- Reports/room-distance-20261221/candy.gif  3938e10419b9154fb1716c6b30a9124439789e0c1a753279a76e94bca1e06832
- Reports/room-distance-20261221/room-r1.png  d17c3fc6ba42ec52647bb0ec242185ea73961a87e432372f0ad89808698b9977
- Reports/room-distance-20261221/views-r1.png  ffbbfa9e361479a127a1c604ab63f1511992cedeb759fecc1ddaff8f585b88f8
