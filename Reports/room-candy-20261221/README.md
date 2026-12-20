# 透视出租屋 D · 糖果雨

基于 4d977369fc2951feed4183729ff37f7a8716cef9。ParkActor.PoseCandy 调整两侧四列的间距和漂移，保持 24 颗糖果、延迟入场、重力加速、翻转、末端缩小和原有 0.049 m 宽度上限。沿浅弧线向外飘，留出头顶水母的位置。

[主相机局部慢放](candy.gif) 取 r4 的 32 帧，间隔约为采样间隔的 1.6 倍，末帧停留。黑色为透视区。[前后对照](comparison.png) 自上而下 r2 旧、r3 新、r4 新，选取接近 0.45、1.25、1.9、2.5 秒的画面。已查看对照、主相机抽帧、慢放解码抽帧和 r4 失跟图。识别预览复现的照片只保存在本机。

三轮均在 BridgeStereoFusion 使用固定椅子照片、本机 CPU YOLO 和模拟头手。分别收到 85、83、84 次有效回包。确认天花板前直接派发 Reward 被拒绝，确认后通过握拳再张开的手势触发 D，四效果共存。失跟后检查池中 32 项全部关闭，识别预览恢复，重新选中后须重新定位。每轮记录 32 帧和另 1 张失跟图。r2、r3 使用 initial.cs.txt，起手阶段共用池里的 6 个光点被记录为 Sweet，统计剔除数量不足 24 的起手样本。r4 按网格过滤，首次观察到宽度大于 1 cm 的糖果在手势后 0.375 秒。最低可用内存采样 3.489 GiB，三轮未记超 100 ms 手间隔。

在 640 方图上，取触发 1.2 秒后各 17 帧、宽度至少 3 cm 的糖果，中心间距小于 9 像素的平均对数从 6.24 降到 0、0。最小中心间距由 4.37 像素提高到 9.49、9.67 像素。只量投影中心，不能据此证明任意视角均无遮挡。未验 PICO、真手或新版 APK。

依赖本机隔离环境和旧版夹具。按 r2、r3、r4 顺序逐轮执行 live.py room 编号、verify.py room 编号。r2 的 ParkActor.cs 取来源提交，r3 与 r4 取本次提交。执行 rain.py r2 r3 r4 统计，rain.json 的 samples 列依次是文件名、达到宽度门槛的颗数、近邻对数和最小像素间距。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  43734a1e26d66e7149d14c2cc665a05e08bfa5a2a59ec249f3a059db55747076
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  30bf311def364ccd8f8c170c08c568342d1b9450aa1fcadbcb54f733b9bce589
- Reports/room-candy-20261221/rain.py  56961cb3ddc193597dc35aac443e8763a3b32048e893893d4b41f6bc8895b2a1
- Reports/room-candy-20261221/rain.json  45eac8c72d60a2e9e4a562f4d804639e0aef297abe0c9a8a4a498130d81d2160
- Reports/room-candy-20261221/preview.png  62090d1707a978c6e07510e5543ae487ee4d95d7feea4ccd2a63d90062d8fe65
- Reports/room-candy-20261221/comparison.png  98e0853ed55e16058cd4a902d9e6d3e7451c38a1d4524e27fe31dba503a86b4f
- Reports/room-candy-20261221/candy.gif  9a52402b08312badf4b2fc2632d0f2c9be45c5dadecbe5ce0cd22216c2f3f809
- Reports/room-candy-20261221/live.py  1c6ff4dca700d6d3b43d72c0a3898c7a1bc85a346c8b71a49fd0d7fcbe85f403
- Reports/room-candy-20261221/run.ps1  7dba5d3ae208c4902eb77085fc8260bdabd63b88dba5b33a750b9a5566a950fe
- Reports/room-candy-20261221/verify.py  44ebe3dbe69ab263f36106de9b8e4993402541254b59f8ecf08523acf60571c2
- Reports/room-candy-20261221/initial.cs.txt  d109e24c675503aae8e733448712f1f7420a4e323647e3acedd67cc63a2fb4f8
- Reports/room-candy-20261221/r2-checks.json  f220525fcf72e12fb9cef81fc42daaae4e6dcd44c43a6d5ce02a8d64576945f6
- Reports/room-candy-20261221/r2-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-candy-20261221/r2-trace.txt  e9e7b25566b2fbf60b5f34bd803c1e934500edad480e51f88aed2d9e4226564c
- Reports/room-candy-20261221/r2.png  92c4fa70b489d2d584d3b224b5b77f431c07d5a10950ef910d16e1d0e482ff14
- Reports/room-candy-20261221/r3-checks.json  64d4df73bbd2b6a51665edf19323350f68809a8f948dcfc45344248e3920afaf
- Reports/room-candy-20261221/r3-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-candy-20261221/r3-trace.txt  9edd1f4dc2d91ce46c7b5e7b85250e7004799eb72f8844b8f7c6040f1de54715
- Reports/room-candy-20261221/r3.png  591aecea050a58744266a08fa8f69d4db685b0bff97a1fc91ef9bfd6d071151c
- Reports/room-candy-20261221/r4-checks.json  dac52ca3e20b2c3ff588034d014477c7d7cbc436b0b3b725d0742ad53bb7d7ac
- Reports/room-candy-20261221/r4-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-candy-20261221/r4-trace.txt  c5510c52dcef1532cce1de5f533a4a074668025b4add133cce2f2e8f48cbf347
- Reports/room-candy-20261221/r4.png  929d8e8616cd533e0820bbcf8eb0ee71b8531388e648045af298bd863c4ace73
