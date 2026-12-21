# 极光湖景展开与横移复核

2026-12-21，源 mr/jc e33fce39fff418530322a16afea0842531fd2d17。Unity 6000.0.33f1，先验证该提交横移，再为 RoomMagicVisual 加入单通道预热，并在编辑器回放中记录采样时间。未改手部失追阈值。

## 视角和放墙

[12 格回放](../aurora-motion-20261221/comparison.png)已看。BridgeRoutes v1 模拟触发 28 项通过。默认、右移放大、左移缩小三种布局各横移 30 厘米，固定糖果年龄 1.27 秒。含关闭重开共 4536 条样本。默认和放大布局每横移 5 毫米最大相邻尺寸变化为 1.97% 和 1.87%。原检查要求三组均缩小，第三组已偏离新雪峰与倒影，现要求所有尺寸均为原值，最右视点固定区域开关窗 136 个亮像素均保持差异小于 5 色阶。3 种投影各 20 个按钮中心射线唯一命中。详见[记录](../aurora-motion-20261221/evidence.json)。采样最低可用内存 3.95 GiB。该回放在预热修改前执行。

## 展开采样

[原失败](../room-aurora-20261221/r1-trace.txt)中，首个非零展开采样 0.1317 之后遇到 179.7 毫秒空档。没有原始分段计时，不能归因于单一操作。预热 r1 使用通道类型 13，Unity 提示该材质无此通道。r2 按着色器的 SRPDefaultUnlit 使用 ScriptableRenderPipelineDefaultUnlit。编辑器记录预热完成，耗时 0.28 毫秒。

[首个展开采样](view-2-23.png)和[四效同屏](square-07.png)已看。LakeSample 列为文件名、帧间隔、准备布局及分配、相机渲染、读回耗时（毫秒）、展开度。[记录](tcp-trace.txt)中首次非零展开采样后三项耗时合计 4.37 毫秒，到下一张采样图 83.4 毫秒。该间隔不是手部采样周期。首次 A 接受前和四效采集后分别记录约 300、960 毫秒空档。A 接受到四效同屏之间未记录超阈值空档。59 条有效录制响应时四效共存，停止回包清除、恢复、断手清除通过。采样最低可用内存 4.16 GiB。

录制 TCP 夹具、模拟关节与头姿，首次导入缓存已存在。未验证全新安装、实时 YOLO、Android 或 PICO 真机。打火机暂停。

## SHA256

- Assets/Scripts/MagicMR/RoomMagicVisual.cs  135b98134d494cd2d51d9784c22acb3db00706534d9a627adbbc9f332b5e5a60
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  dea95c1648242f59faf3051108c478acb6b9b0ab814876e1bae61b2aa5288f26
- Reports/aurora-reveal-20261221/tcp.json  78acaf7f86597c69036e83308e001f393d644c18b265e23167a66ef7cf1920d6
- Reports/aurora-reveal-20261221/tcp.py  9cffa0bf928246e244f58565ce18d33c3f82a0412fcd0ce359cae915ac126bd9
- Reports/aurora-reveal-20261221/tcp.ps1  41d06532077053610c85f41317b965f06197e05e9512364dccf56614d9d979a5
- Reports/aurora-reveal-20261221/tcp-result.txt  dc9900dea3b6ba535582b9640c6de02b96e6b1867b971d7a497cbbe0f33b35a2
- Reports/aurora-reveal-20261221/tcp-trace.txt  3b7622d14086e29d5d43d9925b4e75d1508b590a01ea44bb0bc600131bafc9f5
- Reports/aurora-reveal-20261221/view-2-23.png  fae0be3a98ec1091af413a85424aa76deb38b6eb9b24fe15964ebbdc86777ae6
- Reports/aurora-reveal-20261221/square-07.png  73e3665e16e2b666b12baf4d296d3231a2f11467fabcd0acbf1f31076ea0b349
- Reports/aurora-motion-20261221/casts.tsv  49b830c8bea41d0b8fcafa176f7d2962405af40b4a8761b07abd1d052b4ca7fc
- Reports/aurora-motion-20261221/comparison.png  8380b125398899026449747c05b957e4557a5ad6761c86d5f58a7eefd5885551
- Reports/aurora-motion-20261221/continuity.tsv  ccaf203f6061317f22be596a6dff7119c1eec282ead80505822168c225cb84fa
- Reports/aurora-motion-20261221/evidence.json  c2929ab75454ffff5df45cee7e337c6917a7a8d84548d6b121d8df7a288e6642
- Reports/aurora-motion-20261221/menu.tsv  662ad99c8e7fe5c7c4fe65cece72259dacaf09ede195c516bb3783bf7e764a71
- Reports/aurora-motion-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/aurora-motion-20261221/routes.cs.txt  6b2db9d7e3d8cb8b6a12862eec60d8b9cbdbc97439bf5143f7874deb91848f3f
- Reports/aurora-motion-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/aurora-motion-20261221/routes.txt  d624384e5c68a061f4827d203f18f3c72f5b38f895f63eec9a62640468623c78
- Reports/aurora-motion-20261221/run.ps1  ff2193fdd5ba1c332fd685e34494caac92ecf5ec9d0198e836d64fd0e788b2c1
- Reports/aurora-motion-20261221/samples.tsv  2fb093d2b28903abbd179f48bc79c77dbf60ed2aeb5998544fe359b083b70e7f
- Reports/aurora-motion-20261221/states.tsv  1eb99b86e414fe17fd01cac0e7c4c5cb674d543045dee10126237192b6fb87ef
- Reports/aurora-motion-20261221/sweep.tsv  ecc2c2147fec087aca44e82cfe18952dc41dfc3714a545eca807551336277c85
- Reports/aurora-motion-20261221/verify.py  467063e2d2897ea4322939d28f0259263c827b2af8d67c1cf297fc1f4d4dd013
