# 四季树 B 唤醒

基于 mr/jc 7d4ee196e1c8da647332d7aac4b1e062961d5059。树脸仍附着原树皮锚点，放大眼睛，0.32 秒睁眼，0.16 秒开始扬起嘴角，0.61 秒形成笑容，随后按唤醒时间眨眼。保留五个渲染器。

[旧远景](r2-02-awake.png) · [新远景](r4-02-awake.png) · [新近景](r4-08-face-detail.png)

## 证据

隔离工程基于 android-lake-20261221 输入清单，覆盖 ParkActor、ParkSharedInterface 和树脚本，旧三文件与源提交一致。BridgeStereoFusion 通过保存的发送链路重复 Miti360 双目帧，本机服务源 6507c7832a586fa926d9bccbd65e4bf6dd10c46f。两轮各 234 个有效回包，使用模拟手关节。1860 个输入仅树脚本不同。直接运行 run.ps1 缺少服务握手，改由 live.py 启动。r2 基线，r3 嘴和树皮接近，r4 加亮嘴角。仅比较 r2 与 r4。

固定 800×800 正交全树机位，按 check.py 固定像素区域和阈值，眼部亮点 2 → 25，嘴部 0 → 16。逐帧数据列为非缩放时间、眼高、嘴角与嘴中心高度差。新版 1838 次采样，首次睁眼后 1.2 至 6 秒内最小眼高约为全开的 10%。四季循环、风吹落叶、撤销、打断重置通过桌面回放。隔离改动已恢复。最低可用内存采样 3.763 GiB。

本地复跑需要已有隔离工程、服务、输入和有界启动器，用 live.py season 加未占用轮号，保留 r2 后以 check.py 加新版轮号比较。远景表情仍小，未覆盖斜视、实际手势、户外泛化、新版 Android 或 PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs  778a4be8e0a4220c2428ddbd68f194df2ea0aad10de803aa1438ba6973b2c06e
- Reports/tree-face-20261221/live.py  1aff5e5d9d431938e6828245b208e21f2798d2ce3160444d219cde1dd4b7b44b
- Reports/tree-face-20261221/run.ps1  59bde991e087f7362eb1d95dbae68076d595f7835c960a92dd9c79e81f03d452
- Reports/tree-face-20261221/TreeLive.cs.txt  5a7f06d404913c4eaf54d2701526dd0beaf094999e8c878e66d93d281dc5dcd5
- Reports/tree-face-20261221/winter.cs  c339659ed9618d537bdb4ce136c03039cbe9350fa04ddc4d2a467ccccf118845
- Reports/tree-face-20261221/check.py  559ee6c502e549a7bda061fe541ba17c251a2495393861a470fff57f700e3c21
- Reports/tree-face-20261221/evidence.json  0564a709f7e1d3f09313c1e7fcdfe85beda23de1a7e60bc7b1b9f3244a956fe4
- Reports/tree-face-20261221/r2-02-awake.png  01e0ead0b94950d23cb050d3ff9415ee4be04facc1de7c1a17e0e077232d290d
- Reports/tree-face-20261221/r4-02-awake.png  b96ed9818e5a57a1b9d020cc8bd854eadcfc7990e6e3e4905808f008addcec7e
- Reports/tree-face-20261221/r4-08-face-detail.png  1baec37141867da1bb461e13191f76089eee5569764912be42f236a1bf29c6bd
- Reports/tree-face-20261221/r2-result.txt  9d968cf1d21ee45109616ad949d036b26921a3273efc348d3b6d7b17462cb5cd
- Reports/tree-face-20261221/r4-result.txt  9d968cf1d21ee45109616ad949d036b26921a3273efc348d3b6d7b17462cb5cd
- Reports/tree-face-20261221/r2-expression.tsv  cd44e265c149cfee09cf736b85279472356a7cd468588f67aa7cbb7b415c4724
- Reports/tree-face-20261221/r4-expression.tsv  185718046731e60d02ff0e643ca90dec298e111410441268190022d00c6df2d6
