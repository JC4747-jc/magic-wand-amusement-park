# 站立人形石像 B · 画圈后的伸展

2026-12-21，基于 mr/jc 0bada07b01246f676eeb62c2717e21844c4c74ce。只调整 NaturalStatueStretch 的动画采样进度。起势最多前移片长的 7%，到 46% 回归原时间轴，片长和手势条件不变。

![Unity 同机位，左旧右新](stretch.gif)

BridgeStereoFusion 编辑器虚拟输入 7 案例共 28 项通过。两版各采 397 个样本，画圈触发后双手到半高从 1.267 秒提前至 0.918 秒，腕光从 0.683 秒提前至 0.460 秒。最大抬升仍约 18.8 厘米，后段同进度插值差最大 0.005 毫米以内。已看六对截图，在 1 秒时新版双手已过肩，远景手指仍小。动图每侧取 56 帧主相机局部。

ParkStatue 专项合成 A/B/D 通过，0.4 米适配下抬升 22 厘米，脚和骨盆漂移小于 0.1 毫米。检查撤销、停止、重置、失追、切换及重建，已看高位和重新追踪截图。未验真实 YOLO、PICO、Android 或青铜兽全身动作。新版两次单独运行采样可用内存最低约 4.27 GiB。

本机有界 run.ps1 在修改前后分别执行 BridgeRoutes v1/v2，运行 verify.py 1 后留存 old- 三项，再执行 verify.py 2 和 compare.py。两版输入只差动画源码。StatuePlayback v1 后执行 playback.py 核对 1858 项及测试目录还原。复查脚本依赖本机临时目录的源清单、日志和原始帧，提交只含摘要、选帧和动图。

## SHA256

- Assets/Scripts/MagicMR/NaturalStatueStretch.cs  51165a17f822bdaa2bece6c6ac6c01f3594dad3f198c236b8515307411dbd602
- Reports/statue-onset-20261221/old-evidence.json  4d4964514a1b8933cd1c1f61594cee8c467ce208dba944a8bb9e268220929008
- Reports/statue-onset-20261221/old-stretch.tsv  20895e24ed54823bd5848d64aa1988b9625b0bf2e657a2ae5efe5ca78083585a
- Reports/statue-onset-20261221/old-Statue-B.png  40b3ce365074855ab37b5a7594bc5d2b8c4ced08c35976253c0d3b29c33ded8b
- Reports/statue-onset-20261221/stretch.tsv  fdcead254ddf1b9b1d27fdc8b6f12d67c1469f9b9db8601b4231b2a94ba35195
- Reports/statue-onset-20261221/comparison.json  f30274b29094373b9b8d2f7d82bf58b380c940a08e04339fc48a92d2442469c0
- Reports/statue-onset-20261221/compare.py  94406b34da43f30c8f9ea1d001c1549540925fbe0af074acc320301340d8e21e
- Reports/statue-onset-20261221/stretch.gif  fc5b366e36876ee4931904c1a25a097985dfbf94127621d1f3f8fa9e1f5fb4e4
- Reports/statue-onset-20261221/pair-7.png  3018c767fb247f9b88726ea9f19a6ae0e1962a5de5f40b05bce32b9fadbfa363
- Reports/statue-onset-20261221/pair-10.png  15f8c7232e147c72c31920028bc68c00c74cc8a9252cd971d31ffffa4d550447
- Reports/statue-onset-20261221/pair-13.png  b45a928e243aeca8bd1cdcdc8d6f9064acbb0b19d492cd7b0541f09936157aad
- Reports/statue-onset-20261221/pair-20.png  936bc496e36076e7fc98ed88cc2e1e2743d11d3399a3ca06a869d45079319bc7
- Reports/statue-onset-20261221/pair-43.png  2ee661cf32f23b9b5f293561eaead89c13456500839aa12890c94a5aa39ee5fc
- Reports/statue-onset-20261221/pair-55.png  f1eaf170038afd20f24ec90cc934e25b6deab5a127324b16a0daf6e18828f499
- Reports/statue-onset-20261221/playback.py  5361ffddeba67d033fcfa880977cb99ba9d43b8103823999cebefcb49cbdf775
- Reports/statue-onset-20261221/playback.json  84a39a8702fd53866aac07c37435ac4dd20ad27c4d51d03aacc9e0f0b4a51cbf
- Reports/statue-onset-20261221/playback/gesture-timing.txt  57d73ad10c6b0e5b5408fd0b897c293399ba6332c836f7ab9d4d7e3586263254
- Reports/statue-onset-20261221/playback/result.txt  afcd3b080008825c8b6fc8c7f118dec639c987241e7ada5eec7ed694617ecddc
- Reports/statue-onset-20261221/playback/Statue-00-idle.png  ad44024f25b6ea436ea03cbcccf1cca16f1683d7314b307712cab96e99413fc2
- Reports/statue-onset-20261221/playback/Statue-01-before-stretch.png  a2811c7744c588ce3039202b6463a74a40b8d9c52d62bded96d237f8bb984035
- Reports/statue-onset-20261221/playback/Statue-02-stretch.png  f69d2b8c81f621cb77cd1f7fa80fbc970fd8685d5e7d93607f6a0410f94d45f5
- Reports/statue-onset-20261221/playback/Statue-03-returned.png  513710564e9b10686085366ab5a07f858818e7fc826f47edb73092ee5fb96b8c
- Reports/statue-onset-20261221/playback/Statue-04-stopped.png  93422cf7a9d205ed7d597d41e2c14644d7e82399e0c824aaa9c7d08d613ddc91
- Reports/statue-onset-20261221/playback/Statue-05-retracked-return.png  ad44024f25b6ea436ea03cbcccf1cca16f1683d7314b307712cab96e99413fc2
- Reports/statue-onset-20261221/playback/trajectory.csv  1f864678c41a10ed5eb1ce8ad0eb96518560bde1c3227cf08626d8a9ad199ef9
- Reports/statue-onset-20261221/evidence.json  de7cc754452c12431829d8b446de88ef2fb70468b1cb2e01624b0dce73a592ce
- Reports/statue-onset-20261221/matrix.csv  c9db7a6434d263af12efabfc03109ae9f3ae2065bd2477479acde9e60084e78d
- Reports/statue-onset-20261221/run.ps1  ef926354272c21742088cb0769b2852f7aa806724fb9419d42c240762b5c8ece
- Reports/statue-onset-20261221/verify.py  4b52707a8bdfd643cd3219d80fbf1ad18bdea5b7a27cb34121b3f47ffe1093f2
- Reports/statue-onset-20261221/routes.cs.txt  52db22ee61d4379db2c3e28c44d0425e3581a1918339e8b0b5dea87b30c32459
- Reports/statue-onset-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/statue-onset-20261221/routes.txt  d624384e5c68a061f4827d203f18f3c72f5b38f895f63eec9a62640468623c78
- Reports/statue-onset-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/statue-onset-20261221/states.tsv  48c45fc992c7a9221e51753df0564fda35815e995e078bdb7caf8327622a85e3
- Reports/statue-onset-20261221/casts.tsv  932722ad39f3c0a090b46a23da79c9e6acb805676307c4b69f00b698b8bd76cb
- Reports/statue-onset-20261221/overview.png  b60d9aff7cb29e9e952ee8a7da8ca4e78a64d704db3ce8303ae930be3e33fb53
- Reports/statue-onset-20261221/Tree-A.png  f53430ab5e8cc3b4438c2ce4bfd493c5aad2c450d33bd8c2c3ffb650cb4823b8
- Reports/statue-onset-20261221/Tree-B.png  10e1e4e526ecfda32afcfc01b36eccd07e0962e8a2bacc46c78249ba36b98ac8
- Reports/statue-onset-20261221/Tree-C.png  edfee7c9c87fdd1f92bb662744f4d56d6d16f0a423eeaf44ea1ed5fe7c7ffa1f
- Reports/statue-onset-20261221/Tree-D.png  b64ab4ea0d5571e2992d56833e591e57e7e44345c20d60462879e1ae738484e5
- Reports/statue-onset-20261221/Bugs-A.png  35badce6616ebe5a07454428add426838c95e21762c460e6c955f8fab2de8f39
- Reports/statue-onset-20261221/Bugs-B.png  4c2e643e7a81a7c5ad6a3d5197869a0aea0ba46ce17d820d8e9628cfde09d962
- Reports/statue-onset-20261221/Bugs-C.png  85351f131305b735b8fbdd6c87c995a5c42f8718417c1616ce169f7424f2c409
- Reports/statue-onset-20261221/Bugs-D.png  cc82e77448ce72f44f1bff07c4d8af4d26ab4654d92f2b7b502df31c686fdd70
- Reports/statue-onset-20261221/Statue-A.png  762f8d1f9bd0dfc4a57d13ca69ab2325e9f2d505f2a0e173690f7e5347e601f4
- Reports/statue-onset-20261221/Statue-B.png  bd858225bbff89ebe3240f530325347ebd3b7c4144d75c1f317b7b64b59dc2cf
- Reports/statue-onset-20261221/Statue-C.png  769cb038de9c011e522cdf0d3cf6e8523c25fa2c1989ae0d657dfbdd1c361da4
- Reports/statue-onset-20261221/Statue-D.png  88b383f1128070e17a78e40e95c5eb85313cb449c1bb9b85347a783b0ad865f1
- Reports/statue-onset-20261221/Room-A.png  ed11dd2679b256ab1440f4fca97915183d08eca4c666d71c5fc31c716eae545d
- Reports/statue-onset-20261221/Room-B.png  806f6da71bd5846f72db4e4f8586b00ee90002aef32996099b4a13cb6f833360
- Reports/statue-onset-20261221/Room-C.png  c2c0a33ea695f665eb942a931410c781245668eca078096049cd4a56eca05e4d
- Reports/statue-onset-20261221/Room-D.png  f2d98022627ee102c57f4461a5c59e9d2b999816054886414c12d30d8609cf65
- Reports/statue-onset-20261221/Plant-A.png  2f177ceccfc72dbe733341ae4a880c1e89b5f22b14b3da791f5186121a1a541d
- Reports/statue-onset-20261221/Plant-B.png  269f603af6f6546e27431b26168ccbc1edda8b8662063d2af5f9d01365c004d7
- Reports/statue-onset-20261221/Plant-C.png  d53f34b4d3f97682c11efd1ce0daaed78f3c0e9c28f75fa8fba9800c74c608ee
- Reports/statue-onset-20261221/Plant-D.png  2f8b0a5bb7b9f2997da34f2f4051271991c4bed739e9a0b4d65a18224dd73eea
- Reports/statue-onset-20261221/Pet-A.png  eef7c075b8520c9dca94267cc3fecff41506e08b0f7c076fb32563330bb0128f
- Reports/statue-onset-20261221/Pet-B.png  91bf344e01f5fe1ea17833ecbaa911d19d229bea9c55b74ab7743df6b83b9b7a
- Reports/statue-onset-20261221/Pet-C.png  2447c750bdf48e6f6118897f231dfe6159ffb826c3a27a6ab5b991eb0b27ff48
- Reports/statue-onset-20261221/Pet-D.png  6d972388f58e3d3c71c90506b55d689335aa3303b0131805e3569cd03bd74ada
- Reports/statue-onset-20261221/Willow-A.png  da8bbe20a6a7430ea205818ab3c8a5166842288c7fe43cc2f69c6022c711218b
- Reports/statue-onset-20261221/Willow-B.png  30ab5544cf4e62e955f3cec0b150ed602fca51528c473ac20bd06706a89ac589
- Reports/statue-onset-20261221/Willow-C.png  ee75ee1dd506b7229f157d78bb5c362b4fdc6d61e2f7b1f25f3a4d4b4b747ab9
- Reports/statue-onset-20261221/Willow-D.png  5b156c455d2350c788cb026e4f2f0ce24cd2aad933a554bd8facfeed4e1234e9
