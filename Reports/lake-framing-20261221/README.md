# 湖景透视特写与边缘检查

2026-12-21，来源 mr/jc a6b1da69a2d5b2e546dc0dfd84cc7cff5c140f96。编辑器原先用墙面局部距离取景，墙宽 0.4 米时平面缩放 1.25，厚度缩放 0.5，造成特写四边裁切。改用网格包围盒八角的相机空间投影确定距离。主相机、墙锚、运行时效果和模型未动。新增左右各 24 度特写。

[左侧](room-r2-swan-lake-left.png) · [正面](room-r2-swan-lake-wall.png) · [右侧](room-r2-swan-lake-right.png) · [主视角与过程](room-r2.png)

- r1 编译报 CS0136，修正局部变量重名后 live.py room r2、verify.py room r2、coverage.py r2 通过。核对 1864 项输入和 1840 项恢复，最低可用内存采样 3.458 GiB。
- Unity Editor 的 BridgeStereoFusion 使用固定双目图、本机 CPU YOLO 和模拟手及头姿，323 回包，17 动作序列与上一版一致，超时后重选和重新锚定通过。未连接真实摄像头，未验证 PICO、实际头移或 Android。离线 ripple 序列共用取景代码，本次未重跑离线序列。
- 实看拼图及正面原图。对照 bridge-cooldown-20261221 的 room r1，四边最小透明留白从 0 到 45 像素。下沿水滴不对称，原两列高度差方向判据失败，保留高度读数。改为拟合中间 60% 天空上边界，左、正、右斜率 0.128、0.020、−0.093。该指标只检查成像方向，不能证明真机空间定位精度。见 coverage.json。

## SHA256

- Assets/Editor/CalibratedRoomMagicChainChecks.cs  f22030df1ace238ef900cc9c10fef996a9ad96fd466c0d9eb96ca4f0e88d1d34
- Reports/lake-framing-20261221/live.py  f8dd7bff011e7759efaa93b8a6741c97ef6ae0818a5ce24baf95e32e9bccb323
- Reports/lake-framing-20261221/run.ps1  debb94a4d2e613f35acbe018962ffbfad2921396659370e248726bf1b93a1cef
- Reports/lake-framing-20261221/verify.py  b237dc40746ef7f2b328acf03c253ad24439b05db534277accfbdf0ce45eaf5e
- Reports/lake-framing-20261221/coverage.py  b4fc1ff7eebf18c6d11f11e4de2c2cae7b3143c1ddabe69d4555c36b87339e1f
- Reports/lake-framing-20261221/coverage.json  2dc77bbf91352aae036d5597cef27895e427ad51ed19517783b36d14a70f1d2b
- Reports/lake-framing-20261221/room-r2-checks.json  cf9fc5d368931639fe1377861a75c8d6c85a0735e2f3b68fcda5e9f9295edcbb
- Reports/lake-framing-20261221/room-r2-trace.txt  7fa459746bb7f6377022beb444a614b2fe28bb6008b3515be9fc509d820390ff
- Reports/lake-framing-20261221/room-r2-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/lake-framing-20261221/room-r2.png  0f79fc265d730ad3e75d4e97c2a10fbb75f4e3101631036d99d977cc0c1d093a
- Reports/lake-framing-20261221/room-r2-swan-lake-left.png  862fef9065f0295cfe0555a1c7bdf9e31f2a66506d4a85de1dcb407986e9a9d6
- Reports/lake-framing-20261221/room-r2-swan-lake-wall.png  5a57c4329284b6e815ddddaffdbc5387e759db2b65adbbf52ed0b7feb09dd097
- Reports/lake-framing-20261221/room-r2-swan-lake-right.png  6669f207dd61aee337a340a7b5b1a4ff13292c46f3e9326a5e7ee15ae573b229
- Reports/lake-framing-20261221/room-r2-room-main.png  3af8ed550b2f4df53e390966c208e3f26f33ed8d3d1fcf2dea7e0cf03b1cd2fa
- Reports/lake-framing-20261221/room-r2-recognized-room-effects.png  fc59f076280a9f8d593a7a8a230799e93ac37436ae413a0554afd33d83bb26c9
