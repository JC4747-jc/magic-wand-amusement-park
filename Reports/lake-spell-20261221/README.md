# 出租屋 · 天鹅湖展开光纹

2026-12-21，父提交 f75e86621c560afd25afb609082ab4961e83aca1。沿开窗轮廓推进冰蓝光纹和暖色碎光，随展开进度衰减，94% 起停止叠加。使用双眼共用的湖景 UV，不增加房体、纹理或额外绘制通道。

![掌心聚拢、释放、展开与水母](room.gif)

Unity 编辑器主相机局部，黑色代表透明背景。B 与 C 两段共 48 帧，段间及末尾有停顿。BridgeStereoFusion 至 ParkRoom 的 TCP 回放使用 147 份夹具文件与模拟头姿、手势。r3/r4 各核对 1864 个输入，唯一差异为湖景着色器，隔离项目 1840 文件恢复。四效果、超时、重获、三机位同屏检查通过。未验证现场识别、Android 或 PICO。

![上排原版，下排新版，依次展开 25%、37%、62%、75%](spell.png)

固定水波相位，8 个展开阶段的透明通道逐像素一致。62% 时 16407 像素至少一个颜色通道增加超过 5 级。初次全开严格相等检查发现 960×800 中 141 像素相差 1 级。复核改为全开 RGB 最大误差 1/255，保留透明度严格一致。已看展开对比和动图抽帧。运行依赖本机 android-tree-support-20261221 候选清单和独立 Unity 工程。

## SHA256

- Assets/Resources/MagicMR/SwanLakeWindow.shader  21f43e6a0997a997761e79708eec937ee81e165f31d73b24d3096be49d5ab878
- Reports/lake-spell-20261221/run.ps1  d940878b6b68b97463d0c6b7905722d31710001e1cf01421f904aba215b6a06d
- Reports/lake-spell-20261221/capture.cs.txt  f978678f1fa24d7f7bdb43eb2ca06eb42a57d78d33fab3730487cbd3bc073d46
- Reports/lake-spell-20261221/baseline.shader.txt  e275b1282a36794534419e157e6eccde99b1763a45d1047da7026da5bb49c25a
- Reports/lake-spell-20261221/verify.py  7b8e95c27537af5dac0d98c04db3346ea9a8f34ff75c07c6b4e32331a1d4e530
- Reports/lake-spell-20261221/result.txt  dc9900dea3b6ba535582b9640c6de02b96e6b1867b971d7a497cbbe0f33b35a2
- Reports/lake-spell-20261221/trace.txt  975eae208a5d43219c9c1afc5126eafb8b652f3711220e027b609729b1e2eeb8
- Reports/lake-spell-20261221/evidence.json  235c6bf4b378fa864813cc2dde8bdd0be7bfb32f2eefb15ae119303f4fd6703a
- Reports/lake-spell-20261221/room.gif  8afc6f175b3cef41051d53a04b496bd7ca29c84f45029933bbef64c21bf007f0
- Reports/lake-spell-20261221/spell.png  773184a59d802dc5420da315c13d909a8650f347b1e164ab942a40882d4165e3
- Reports/lake-spell-20261221/angle-0.png  45540b1163f20fea37e0b21ca58b4a2391c21e8d1f367028009cbc47bd266db2
- Reports/lake-spell-20261221/angle-35.png  cc551613180adbffb7defc4e8a796c107066d36d7607bcc891d161f2dd67dd6c
- Reports/lake-spell-20261221/angle-52.png  d6fe3996421ff72780783ab8b03fa19f0098856691595fc4312fdb2cff145045
- Reports/lake-spell-20261221/ripple-0.png  9b344f3284bcbac221113e96ccf3e2de950396cce3ba4ed7e468fe84e741d943
- Reports/lake-spell-20261221/ripple-open-62.png  3deef2a0de5b362ffad3b988b60a1bc81a3b8a5fc4c5536bfc5c8bfd6b0cc125
