# 树场景菜单与旋转光弧间距

2026-12-21，发布父提交 3d41b17a523176b440e38d8934b1a490af133ca0。只有创建树场景菜单时把面板中心从 -0.445 移到 -0.47 米，宽度从 470 收到 446 单位。按钮仍为 140 × 55，列距 150。切换模式、失跟、恢复时不重定位，状态栏仍单独换侧。其他场景默认宽度 470。仅限此次取景的验证结果。

![同一主相机，左旧右新](layout.png)

四季春天、柳树自然和暗色三张主相机图都已复看，左侧菜单没有压住树根光弧，部分柳枝仍接近菜单上边。对照取自 canopy-blade 的 main-spring.png。1024 正方形、纵向 60 度、树高 60 厘米、根部深度 1.66 米。按光弧外半径每度投影，面板右边到光弧最小水平间距约 8.60 像素。每个画面 19 个按钮各测 9 条相机射线，逐一用生产 TryButtonRayHit 排除其他按钮，合计 513 条。rays.tsv 记录画面、按钮数、射线数、面板左右视口位置、间距。仅验证几何命中，未验证真实手臂可达性或其他视角。

在项目根目录运行本目录 live.py season 1、live.py willow 2、verify.py。柳树 r1 第 94 帧定位过期，r2 将宝箱检查拆到至少相隔三次新回包的位置。probes.tsv 记录阶段、回包计数、Unity 帧、秒数，计数 85、88、91、94。未调整生产时限。两视角逐枚核对 7 枚金币。

沿用 6507c7832a586fa926d9bccbd65e4bf6dd10c46f 的 1858 项输入及隔离服务。相对基线使用已提交的 ParkActor、ParkFeedbackMeshes 和本次 ParkSharedInterface，替换编辑器检查并加适配器及 meta。还原 1840 项。BridgeStereoFusion 至 ParkTree，CPU YOLO OIV7、重复 Miti360 双目固定图，000003 漏检用于失跟，模拟头姿和手势，235 / 136 回包，最低可用内存采样 3.67 / 4.04 GiB。原始截图、服务和构建输入哈希见 evidence.json。生产树权重、Android 和 PICO 待验。

## SHA256

- Assets/Scripts/Perception/ParkSharedInterface.cs  1ad6c8ca879acd512d4015b8e574aac36bc8ec33ede8eb99bbd6f6f84a3fbfa5
- Reports/canopy-menu-20261221/evidence.json  4911aaa2c6d377fa33829038ce149f7fbbe2c10314bdd4c36254a92b2cef2feb
- Reports/canopy-menu-20261221/fall.txt  a7ce334097684a94768a2e07a9faa79ac94c877494abb283bd4f24e9ccd9c51e
- Reports/canopy-menu-20261221/gust-motion.txt  19f993c5e908efa5443c99a00e74367c09453e562797b615ab8e972d0a2fa41a
- Reports/canopy-menu-20261221/live.py  1aff5e5d9d431938e6828245b208e21f2798d2ce3160444d219cde1dd4b7b44b
- Reports/canopy-menu-20261221/orbit.txt  8493baae09955aeb383d0d62d2d40a035e356a44e2c2f0a2544969fdec7f373a
- Reports/canopy-menu-20261221/run.ps1  bd94823f440c2ddbb5ca58d16f86802d3f5f88338a9b3303eb585a3e855fd746
- Reports/canopy-menu-20261221/season1-foliage.txt  d77b4e6de03be9ac13aff5cbded5a149fe38ee4efd58e52e5d5592783a35bfb6
- Reports/canopy-menu-20261221/TreeLive.cs.txt  5a7f06d404913c4eaf54d2701526dd0beaf094999e8c878e66d93d281dc5dcd5
- Reports/canopy-menu-20261221/verify.py  a874bb684cbde094d3f08015b4ebb459b5722486cc23df9a34f2bdb21066cd29
- Reports/canopy-menu-20261221/willow.cs  974ad0fdbea2b92cae474e9fe265621c55f16501e49a35c392325a1f343213c6
- Reports/canopy-menu-20261221/winter.cs  2d1f25abe6aa3cc40b7893cee4a1801d73a93b242a4dc022d4add617284fbfc3
- Reports/canopy-menu-20261221/winter-gust.txt  2a6519d92d64d0312179c19fc127fb78740d4e2fecc45f37d56dfbfd745ea405
- Reports/canopy-menu-20261221/main-spring.png  44f776e390f0b76c3a2858cede8886a26d3f733f13fd0eb87e6b7218f6349dbf
- Reports/canopy-menu-20261221/main-natural.png  cf46fe44d18a617623de58ba12e90b787ee17d5f1ac9d4b126c851a93524e95f
- Reports/canopy-menu-20261221/main-dark.png  247d8bda7813108538625dd233885cd307bc7995fb7f692c7f045863856165a4
- Reports/canopy-menu-20261221/blade.tsv  365984b7f8e5fde8cf8b90d3434d2455736e34d1ebc26287770c55aa62e43144
- Reports/canopy-menu-20261221/chest-coins.json  37beed95b8d4011d4477c811fb7fe84b8373aff303759445de76737c7803155c
- Reports/canopy-menu-20261221/layout.png  a66278c590412228875b33de6cf82d5d39377b246a515d7a1550eca8a7e9ba45
- Reports/canopy-menu-20261221/probes.tsv  f7087239c31778cb5a4b0ded8872bcc9eff16be678dd7e8161eb1588ebeb3c99
- Reports/canopy-menu-20261221/season1-focus.txt  00079b6943f832257e97cd1faa737ea28867182cf38bafb13576d08ae1843e14
- Reports/canopy-menu-20261221/season1-gesture-timing.txt  bd60f22e8f0ff9d0a577801b299340bcd020786f0a9d665bfff10c0ce459974f
- Reports/canopy-menu-20261221/season1-public-picf-chain.txt  d91ce08602ef2ac4da32dbec0b958548729c33c6d64226d7962d7bae7e46cce4
- Reports/canopy-menu-20261221/season1-result.txt  9d968cf1d21ee45109616ad949d036b26921a3273efc348d3b6d7b17462cb5cd
- Reports/canopy-menu-20261221/season1-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
- Reports/canopy-menu-20261221/season1-swipe.tsv  5506f58e294da445b5e33b98e8558cb07aa8974edc22e8f7df3024d04a939e04
- Reports/canopy-menu-20261221/season1-ring.tsv  f7b61c92a5a2babcd323514dc397c876b2d007628cc961a2c15dd1cec3817bb3
- Reports/canopy-menu-20261221/season1-rays.tsv  716089fa75135b95a13fb261576c25f51e09f2643dbefd912de651d43d772d90
- Reports/canopy-menu-20261221/season1-boundary.tsv  d230632d2df36bd114e695a15de250d7628c18387e9713ca7e0bcdfe7597f521
- Reports/canopy-menu-20261221/willow2-focus.txt  650ce2ab6304483e82c74735a2ef4fe372e8bcad106d64728502d9130fdcf7e7
- Reports/canopy-menu-20261221/willow2-gesture-timing.txt  7373303d223590822c2b8bbe416b41c6876e3895dd47e7b7dc57b7813203d6f4
- Reports/canopy-menu-20261221/willow2-public-picf-chain.txt  ad511c49698a4cd7a47ee3e984c16edfdf2c0d86ada0c71aa443bfaf08fd2718
- Reports/canopy-menu-20261221/willow2-result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/canopy-menu-20261221/willow2-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
- Reports/canopy-menu-20261221/willow2-swipe.tsv  2cd28f5e0d087e1b7116772b85a4ce8432f89a7eabba1ba5efab4ac8adb24ba0
- Reports/canopy-menu-20261221/willow2-ring.tsv  237ffe1b73cfe2516dcdd3779816d2801c88d9d79a2d57d0fcecaaff0d73f9b7
- Reports/canopy-menu-20261221/willow2-rays.tsv  90d507664c85b8a5547f5d43a1acd30260d45e41fcce31eb669dfe9a909001ff
- Reports/canopy-menu-20261221/willow2-boundary.tsv  d230632d2df36bd114e695a15de250d7628c18387e9713ca7e0bcdfe7597f521
