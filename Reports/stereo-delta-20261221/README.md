# Bridge 双目分次到帧

2026-12-21，父 a82e759a729a05ed36fce3228d20f09ccce844c4。参考 8e6c1cf4e5bda1afe8df5f0881c6aa28fe69aaa4 的 StereoPairBuffer 双槽匹配。未移植整套采集和定位器。ParkStereoReceiver 在等待回复时持有灰度数组，因此仍沿用原图像复制、翻行、灰度转换和录制，避免覆盖识别中的帧。基线 8359a0cb 不动。

Park 接收启用期间每眼保留最近两份独立拷贝，按最新可配左眼、最小时间差选取。采集游标只前进，已配及更早帧不再使用。停采重开使用新窗口，非 Park 路径仍需同轮到达。最多四张紧密 RGBA 约 4.69 MiB，不含临时分配。保留 5 ms 曝光差限制及接收端时效与头姿检查。

根目录用 Tools/compile_magicmr_managed_bounded.ps1 依次运行 -Target MagicMR 和 Application，均指定 -RunId stereo-delta-20261221 -RuntimeRunId stereo-delta-20261221，随后运行本目录 verify.py。编译产物及清单仅本地留存。Unity Editor 缓存配置下两程序集编译通过。抽取生产配对方法测试 5 ms 边界、超 1 ns、重复、逆序、覆盖、重建窗口、最近匹配、载荷关联和双向迟到。合成输入每次轮询间隔 55 ms，同一曝光相隔一次轮询到达，每方向同轮策略 0/200，缓存策略 200/200。对照为同轮策略，未执行旧版应用。

以上只验证配对逻辑。尚未测量真实设备丢帧率、失追位置、动画稳定性、延迟和内存峰值。09:38 的 APK 不含此改动。

## SHA256

- Assets/Scripts/Perception/Stereo/PicoStereoCapture.cs  a09b8fc1132c1aea06e6d0f1e6374ca4319a1262df75a9c790b86aa435cdad61
- Reports/stereo-delta-20261221/verify.py  2ad21d0286191ad3abe7faadf730a07c1f461c1a07dcebfef09967501c2a2b8d
- Reports/stereo-delta-20261221/evidence.json  1573e6538c77de119eb95d5694b5695ccc6d7e3c952755e38b5b7c1d3fa985e6
