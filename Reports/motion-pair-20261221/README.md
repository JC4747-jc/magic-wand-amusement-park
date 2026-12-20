# 主相机连续帧与出租屋风格切换

2026-12-21，来源 72cd28327be6e7fecf8988b38a1c5305a87732a1。与 Android 候选逐项比对 1858 个文件，另加编辑器测试脚本与 meta。Unity 原 BridgeStereoFusion 菜单，虚拟预览与合成手势。六条路线返回，13 次触发和 60 个负例通过。未改生产代码，未测实时识别、真机透视或 Android 运行。

[石像伸展](ParkStatue-2.apng) 从画圈识别起采样 78 次，末次 5.34 秒。查看 [五帧](stretch.png)，约 2.70 秒双手举过头，局部最上方亮像素行号 70 → 49 → 70。覆盖人形虚拟石像，未覆盖青铜兽。

[水彩](ParkRoom-1.apng) → [赛博](ParkRoom-2.apng) → [湖景](ParkRoom-3.apng) 共 22、22、36 个采样。两次捏合风格状态依次为 1 和 2，再画圈释放。已看 [三阶段](styles.png)，地面网格仍可见，与湖景右下轻微重叠。黑色是编辑器背景。四段 APNG 按时间差取毫秒，末帧停 100 毫秒，已逐采样解码比对主相机裁切区域。

v1 首次读回间隔 382 毫秒，石像未完成。v2 提前预热相机，两场景通过内部断言但未满足启动器六场景要求。v3 完整六场景通过。前两轮的日志和测试输入哈希在 evidence.json，未计入通过。verify.py 需要原始隔离工程、采样文件与本机 APK。糖果雨另见 [已有主相机记录](../room-distance-20261221/README.md)，本轮未重测 D。

## SHA256

- Reports/motion-pair-20261221/ab-v1.cs.txt  116d64d2d903dcf9c9c1a4eb1c724b1230c8db8872c6038952915336d716943b
- Reports/motion-pair-20261221/ab-v2.cs.txt  ab7b1716158adcc09df496ea7a11d55d4f8f2119af46661a0403659ade2ce12d
- Reports/motion-pair-20261221/ab.cs.txt  ce69b7f5c53a3c1782a53f76bb974d411a73abdb9b2b70af2c6d075f0d4633e4
- Reports/motion-pair-20261221/ab.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/motion-pair-20261221/casts.tsv  381f7d948a2b11a959bba89b2b16eac5753ce7be8f6932ab8d995f9b06d84956
- Reports/motion-pair-20261221/effects.txt  219d6d49129ee1fb7fe020c62bc042a7eec30132666e0ee8a9b968391227cf66
- Reports/motion-pair-20261221/evidence.json  281ef052e27387a5678e423d105db55be8ac64a16aa51201314ecef383feda20
- Reports/motion-pair-20261221/ParkRoom-1.apng  609096444bb2da4e8446edb77783f0fd9c5c00779edeb2317a5881093a6f5c3c
- Reports/motion-pair-20261221/ParkRoom-2.apng  3a7440dbb210f9104b3d4fd7b063ff7a0de233751bc3d31d26e342d9d4767c8d
- Reports/motion-pair-20261221/ParkRoom-3.apng  ae5af07054770b4490c111d86ab7e2a3909b2ac14489b1bc3e13d809330a1f3f
- Reports/motion-pair-20261221/ParkStatue-2.apng  0226a265ff364fc23ae87902f389409dbd17e9fbab4807a2bf2c4710029f4eac
- Reports/motion-pair-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/motion-pair-20261221/routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/motion-pair-20261221/run.ps1  ff8e7700413227aa23ae3979a098ee364195e1f7f6d522be8591144fc0445591
- Reports/motion-pair-20261221/samples.tsv  2f566ebdbf8bb93ea21ebd4c7ec1e84a9735e0ef4af00cf9723adf452232a018
- Reports/motion-pair-20261221/stretch.png  8acd0935c99c87558310280402910b6dcee1328c5d1e4c62697eed8ffc2b1dc3
- Reports/motion-pair-20261221/styles.png  e1e8dfeaa6561f5c529197d1dbb5dffddc3e9ac666e6ceb43a6adc928fb24f1b
- Reports/motion-pair-20261221/verify.py  c6a91997e0a8c026c533e187ce32a576f4e09f586a1227aa5de147e3c077abcc
