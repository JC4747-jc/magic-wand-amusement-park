# 出租屋 D · 糖果雨错峰下落

父提交 3e8251e1efbb32a5cacade9e9173323c46904d2e。天花板确认后，24 颗糖果在两侧各四条轨迹循环。同轨三颗按相同周期错开发射，保留摆动、翻滚和加速。中心留给水母，约 30 厘米后缩小回收，无地面碰撞。

![上排原版，下排新版](comparison.png)

[新版 48 帧](rain.gif) 为透视层近景，黑底表示透明区。BridgeStereoFusion 路由至 ParkRoom，录制输入与模拟姿态手势。四种效果共存后调用实际姿态函数，固定 576×600 机位，0 到 2.4 秒每 50 毫秒取样，初始无可见糖果。世界尺寸至少 3 厘米的糖果累计 756 和 765 颗次，投影中心间距小于 21 像素的配对累计 220 和 3 次。同一对可跨帧计数，不能推断其他视角的遮挡或物理碰撞。已看三组同框对比，新版仍有少量贴近。

两次峰值均 24，追踪超时和同实例重获后首次再施法前均检查 32 个对象关闭。核对 1864 输入、147 个录制文件和 1840 文件还原。可用内存最低采样 4.23 GiB。未验实时 YOLO、Android、PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  85e551b0957a99e7c57035a2cb9adcb97bd349fb036fde01d04baae589f0673b
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  85f6eeb64609ab25edd8e61a0af783b78e59c59d3b5863ba92ffdee3cd048927
- Reports/candy-lanes-20261221/run.ps1  f374e1f601ef176d70f62ecc87c24ddc29d321d62dc86136979f9a28663198d8
- Reports/candy-lanes-20261221/verify.py  f66fd524b012f2c05ec5cbf6357664783bfdd2524ddf8f39dc381b013737c976
- Reports/candy-lanes-20261221/result.txt  dc9900dea3b6ba535582b9640c6de02b96e6b1867b971d7a497cbbe0f33b35a2
- Reports/candy-lanes-20261221/trace.txt  87fcbf7f31f854b0eb2ed860022822186099e3560edef88a8e8ea9e677f40fca
- Reports/candy-lanes-20261221/comparison.png  74f6eb3bc4ab5d0f10aa86ca3b51573378d81d866c6ccd3fd8cbfd074670fab6
- Reports/candy-lanes-20261221/rain.gif  4d49a3b6ce6a4bffd4d534bf630d70d0f3a39a08ad2bee59309f34a383328dc4
- Reports/candy-lanes-20261221/evidence.json  9ec8af39bc8ae173969dae0d392c5cf0d83a245444395210ce0cec541a54987b
