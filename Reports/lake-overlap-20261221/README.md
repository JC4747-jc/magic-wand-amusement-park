# 出租屋 · 湖景边缘与水母同屏

2026-12-21，父提交 812aa4221cfe89bfa12e25e864be71b8dbf997c0。SwanLakeWindow 在展开进度 66% 至 98% 时将天空与两侧的随机蚀边过渡为连续轮廓，保留少量颗粒。下方水珠、天鹅和水面运动逻辑保持原样。未加房体。

![Unity 主相机湖景与水母](room.gif)

动图拼接 B 和 C 的主相机局部，各 28 与 20 帧，段间和末尾停顿。黑底为透明区。BridgeStereoFusion 至 ParkRoom 使用 147 份录制输入、TCP 和模拟头姿与手势。四效果、超时清除、重获、中断均通过。未验现场识别、Android 或 PICO。

![左原版，右新版](edge.png)

960×800 同相位完整湖景前 530 行，alpha 大于 120 且上下左右无同类像素的点从 31 降至 2，覆盖从 189744 到 189775 像素。天空上缘仍有小缺口。开窗 62% 全图、完全打开后中心天鹅区域及最下 200 行与原版逐像素一致。r1/r2 未锁定开窗水波相位，早期对比有差异。r3/r4 固定相位，并以落珠所在的最后 200 行作为下沿检查区，排除轮廓过渡区。

[正面](angle-0.png)两者分开。[35°](angle-35.png)和[52°](angle-52.png)用独立测试机位分别渲染两层及组合。湖景 alpha 超过 220、水母超过 80 的交叠区有 2855 和 2922 像素，全部相对单独湖景有大于 6 的通道差异。已查看三张截图。仅对应这组墙面和视点。

本机 run.ps1 依次使用 r3 原版和 r4 新版，verify.py 需原始输出和日志。两轮 1864 输入只差湖景 shader，1840 项还原，最低采样可用内存 4.04 GiB。

## SHA256

- Assets/Resources/MagicMR/SwanLakeWindow.shader  e275b1282a36794534419e157e6eccde99b1763a45d1047da7026da5bb49c25a
- Reports/lake-overlap-20261221/evidence.json  4d432b0046240864ef6f685f64679b9cb8e3e73bd88f8609d8b010658496f875
- Reports/lake-overlap-20261221/capture.cs.txt  f978678f1fa24d7f7bdb43eb2ca06eb42a57d78d33fab3730487cbd3bc073d46
- Reports/lake-overlap-20261221/run.ps1  d89ad4e6a4460379f542fa48d2fbf470c307519ccf41a5b1315e865da3c70535
- Reports/lake-overlap-20261221/verify.py  e21db26b898864e6a06c9402b0574255b91c25b2e47a090f887f7ad8b140f319
- Reports/lake-overlap-20261221/baseline.shader.txt  f496bb21c8c875c70d8e2d6676c220fe4f964fedea1d83b43b2d0d7f2b09102f
- Reports/lake-overlap-20261221/trace.txt  5c1088ee98b720fe8b4a44d4f809231413d8e6ac653488dbb769fb837866ad12
- Reports/lake-overlap-20261221/result.txt  dc9900dea3b6ba535582b9640c6de02b96e6b1867b971d7a497cbbe0f33b35a2
- Reports/lake-overlap-20261221/edge.png  24e6eef7b47d7bdeab1f7bc968caa86cf99e422c8305b3ea4f01e180013859f6
- Reports/lake-overlap-20261221/room.gif  9b64542260e585b95079a27b669899a176e0afc014214fa025357e2c9a2c7e80
- Reports/lake-overlap-20261221/ripple-0.png  b11bbe9a30e34dcf4fe87c92ffcca33f2c4512d1b702a7db898d9682a59ec267
- Reports/lake-overlap-20261221/ripple-open-62.png  82ab62c26b13ca396f3b3443a7375873ba0ed9634f964f4a96c63c2e56558295
- Reports/lake-overlap-20261221/angle-0.png  8c8a95dd05a01149959fe219706ce49aa14c85cc3e99b6e25cccb8ec35db628c
- Reports/lake-overlap-20261221/angle-35.png  2c85cd6293fb2c57a24b945c161a84cdd886c675a5ed1b53a406c784885c43f3
- Reports/lake-overlap-20261221/angle-52.png  0e92c12d450afef014feb9262f2d10c17b90e461dbf399651959240633b5b283
