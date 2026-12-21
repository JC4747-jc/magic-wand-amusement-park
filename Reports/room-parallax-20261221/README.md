# 出租屋 · 湖景侧视和水母遮挡

2026-12-21，源 1857d33bea40e0735de75d488beb9afd29c498b0。两次测试使用相同的掌心光束和临时采样脚本，1864 项输入仅 SwanLake.png.meta 不同。r1 原版双线性，r2 三线性，mipBias 从 0 调到 −0.45。保留原始图像、GUID、透视和水母位置。

![天鹅局部放大两倍，上原版，下新版，从左到右分别为左移 18 厘米、正中、右移 18 厘米](birds.png)

已查看两组主相机三视角和天鹅对照。右移后喙部和山脊较清楚。按相同湖面中心截取 84×45 像素，亮度梯度均值从 18.17、16.99、15.58 变为 18.85、18.79、18.73。只反映三张静态局部边缘的变化。移动中的闪烁和头显采样开销待验。

![掌心、飞行、展开三阶段](flight-r2.png)

三个时刻各从同一帧横移相机采样，中心帧与原相机采样逐像素一致。三个时刻均有 1536 颗粒子。

![同屏局部](layers-r2.png)

在 1024×1024 主相机逐层关闭水母和湖景，用单层画面和两层均关闭画面的最大通道差大于 12 计算轮廓。三处新版水平间距为 24、18、13 像素，零重叠。两轮取景时水母漂浮相位略有不同，间距变化不归因于纹理。黑色代表透视区。

BridgeStereoFusion 固定教室双目输入、真实 CPU YOLO、模拟手和头姿，各 328 个有效回包及 17 次动作。椅子识别与手动空间确认分开。两次均复核隔离工程还原 1840 项。verify.py、sides.py、compare.py 依赖本机原始日志及截图。尚未更新 Android 包或验证 PICO 双眼与真人交互。

## SHA256

- Assets/Resources/MagicMR/SwanLake.png.meta  1f000b6ffa0f4469059b3e54d0b8545bd9c7f879a0dad7a049823b59f67a4b12
- Reports/room-parallax-20261221/Before.meta.txt  e7c26cf273a629cb74f706995b414fa1d2aed4323b9d27c67129383888f9b745
- Reports/room-parallax-20261221/Side.cs.txt  a114b986c3ef8785afbbcf3231181faf95af39d9aa8e34d013af9c7b303929d8
- Reports/room-parallax-20261221/compare.py  330546460424096fadf6ff0f158503ab22292e820956e2ef00cba93e33bc7406
- Reports/room-parallax-20261221/birds.png  16d55f232a9726f8a0fbc3d664744817e10dcb12fdcfe10d6e9c4c7d69dd7e98
- Reports/room-parallax-20261221/birds.json  91c1a8623bb6072de462b9139fefeee8016e9277e9f2935535c2f756e8d125f6
- Reports/room-parallax-20261221/sides.py  15f7658f04d3101e76082b1e0a4e2f8e3a501956520e75d37b384da284e6a842
- Reports/room-parallax-20261221/sides-r1.json  4887c8caf680e95d83595d2f9d3c4f9ea5aeddb29f144d5a5653817ae82afa95
- Reports/room-parallax-20261221/sides-r2.json  b9daf6795bf87b6cab01f25e9db3f76f7487643f35a2871adce9b97c0d25e8ee
- Reports/room-parallax-20261221/flight-r1.png  20ae19f233c69cf422c0c49689e9a5e5c4909d98a6fbb4cc798adc09d478911c
- Reports/room-parallax-20261221/flight-r2.png  48cc4de5a63a0256034162809ddfcdeecb31f766de9fb46ae4d9d71da937e2b0
- Reports/room-parallax-20261221/layers-r1.png  ffa2a9e8b719e999e6a8d3de42b4c395b5829cf59c21ab7b15d363e3e38a13e9
- Reports/room-parallax-20261221/layers-r2.png  85eb91dbd77562dd7269be149dd4bbdeb321eae1247306ff9787a0b5d1441d3a
- Reports/room-parallax-20261221/live.py  e4234d1c22d0aa51d13e5f5a6ad5278600d4b8df7fd3f9f7fe8b79ff18ad8ecf
- Reports/room-parallax-20261221/run.ps1  a9ac3d597ef94a47c80c333ada8d517663b0a42ceaf467431a7a5bd8d1d85924
- Reports/room-parallax-20261221/verify.py  04a9b13c4bf1386eb149b5c70aafb699ca2a8bb258d89aaff773b25d93198e5e
- Reports/room-parallax-20261221/room-r1-checks.json  a38af77ce6ba1186bbb7a765b320017dab32141269da9a6af37226f33bda4482
- Reports/room-parallax-20261221/room-r1-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-parallax-20261221/room-r1-trace.txt  01304cede727b2fb26a1e43bb632e21555f598fe468cd8047246f3d5f4225ec9
- Reports/room-parallax-20261221/room-r2-checks.json  d58e8a7a2b93566c259b5123d0dc75b03227bd79ced30b75bc2ae8b636cd7bcb
- Reports/room-parallax-20261221/room-r2-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-parallax-20261221/room-r2-trace.txt  050e008adf4acdf6edb0204a9a661fe3cc3386d4d0e4adc9184e3bac0a194902
