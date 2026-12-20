# 出租屋 · 水母口腕侧面褶皱

来源 a82cba338b206cd8ca71ec7287875b8dd40d775c。调整四条口腕横截面的弧度，沿用网格、中心线、摆动与透视设置。[主相机慢放](lake-lamp.gif) 取 r2 的 48 个采样帧，段内约半速，略去等待。黑色代表透视背景。已查看抽帧、r2 拼图和两组对照。

[同相位对照](pairs.png) 每两行一组，上旧下新。r3 旧版与 r4 新版共用仅测试用 phase.cs.txt，在完全显示后用生产 StepRoomJellyfish 取样并恢复相位。匹配 8 个相位，伞盖顶部行逐对一致。pairs.json 每项依次为序号、弧度、旧版和新版统计，各列为顶行、亮像素数、少于 5 个亮像素的行数、至多 4 像素的小连通域总面积。主相机 640 方图，局部从伞顶向下 36 至 68 像素，最大色彩通道大于 135 且透明通道大于 50。亮像素 2865 → 3287，八对均增加。两项稀疏指标均为零，不能区分单根口腕断点。侧面轮廓更厚，细线及伞缘仍可见点状间断。tips.png 为非同步自然运动参考，未用于同相位统计。

本机 BridgeStereoFusion 链路，固定椅子图、CPU YOLO、模拟手和头部。live.py room r2 使用原测试，r3/r4 使用相位测试，逐次运行 verify.py room 对应编号，再运行 measure.py、pairs.py。沿用之前的隔离工程、测试夹具和本机备份。外层启动余量 6.25 GiB，Unity 启动门槛 6 GiB，服务和 Unity 分别保留 3.2 和 3 GiB 停止线。各轮 1864 输入、1840 文件恢复，回包 73/73/74，四效果共存、失跟清理和重选通过。最低可用内存采样 3.47 GiB。r4 第 62 次回包附近记录一次 116 ms 手样本间隔。未验证持续帧率、PICO 真手、双眼与真实遮挡。此改动尚未打入 Android 包。

## SHA256

- Assets/MagicMR/NaturalJellyfish.shader  89ab87fc8f27432da9e39acf7310e92cb6f836ea94d76c3f2fd71877e1077af8
- Reports/room-pleat-20261221/analysis.json  9f61bcc5fcc77866d9c63f498418f18dc2f0ee01b7f09b609778ba56133334cf
- Reports/room-pleat-20261221/lake-lamp.gif  d8d68ca6b41a7479fd08826c375950a9083395336b7dfbf02d56ef70e7ba87f3
- Reports/room-pleat-20261221/live.py  320059c133d44b0c55097aa25fd9e966bfdb333ec246184f33e0355e8bdf5c2e
- Reports/room-pleat-20261221/measure.py  7f5a0f95c81a0e2510bbdbffb21de3f458e52d934acf43c078c169abfb99b043
- Reports/room-pleat-20261221/pairs.json  786e2de27d19df13db18f03eeb5b66aa8a4348eaeaee91c375658372b89cf2a7
- Reports/room-pleat-20261221/pairs.png  7c1f17a0c6017b256f10813dc71414342344bd3854a840692fed58d213359cd0
- Reports/room-pleat-20261221/pairs.py  52170779c1731e6ad2723cd79395a1705703b149c7884d58b7ae5e3dc71b90d1
- Reports/room-pleat-20261221/phase.cs.txt  c8f9905cf2fe61d159beab3667adca59ede92cd86a6aed21d95ce29f3c2ef76f
- Reports/room-pleat-20261221/prior.shader.txt  c90bbaacf5fe496c6cea0cc0b45b18b85563cad8e4a35e25a3363a9e4aa65b3b
- Reports/room-pleat-20261221/preview.png  03ef19b1639d8064516b5309dbaa73a36f4f388eef84b0b8476361435ef70933
- Reports/room-pleat-20261221/run.ps1  1fb0a4c62d79fd929103f22d9dead433e2db25ce5d9bb9c3597ab0a322fd0269
- Reports/room-pleat-20261221/tips.png  b043c24f9be03852980be6acba43f4ab6b7791af29681a16cf47f9ec46475046
- Reports/room-pleat-20261221/verify.py  a27ae326e134c0218494b4b0871b0ae5d54c920b09595df1ce688ece232bfcb5
- Reports/room-pleat-20261221/r2-checks.json  3a14d87af8263611b37aadc68f5e10c95f9eea8c06a6e21985d3f146055d4999
- Reports/room-pleat-20261221/r2-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-pleat-20261221/r2-trace.txt  6f525f9fbc6d358c3d2dc1270cec470c0cf9a0969db8f1188cdc2eea19d4f71e
- Reports/room-pleat-20261221/r2.png  f2111937a26a08be369be2d6dd7bb6bc9e515b849b84057328730d86953165ed
- Reports/room-pleat-20261221/r3-checks.json  f98b49b18015d48d43b310606521eecd79cda110b5e55d4c12ab87b51a2f4600
- Reports/room-pleat-20261221/r3-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-pleat-20261221/r3-trace.txt  55dcd35c4c147a12fcbc5b504701747132884cbdea28456be4b1c5561a29b499
- Reports/room-pleat-20261221/r3.png  2600b68c5f4be0e9239518354eb2c4954d1b853a74c8c913999991f114004857
- Reports/room-pleat-20261221/r4-checks.json  d57571f30a56aa541784ab87dff08dd54b791e7fc930adfce4e7f68120d6db3b
- Reports/room-pleat-20261221/r4-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-pleat-20261221/r4-trace.txt  c2c2bae451d1d97624ed2209e271f430e9cea76078e0f094554d197d6ddae3cf
- Reports/room-pleat-20261221/r4.png  9d6c33d71129c9d5c95c07fc67d9b5f4debdb7fc54967713245dc33b682e5501
