# 树木选中光弧与横挥复测

2026-12-21，发布父提交 495fe5fcbbb06e028db047d773df5179cfc5a18b。Unity 基线和推理服务来自 6507c7832a586fa926d9bccbd65e4bf6dd10c46f，至发布父提交的 Assets、Packages、ProjectSettings 无差异。沿用 android-distance-20261221 的 1858 项输入，替换 ParkActor.cs 与隔离编辑器检查，另加测试适配器及 meta，结束后确认原 1840 项还原。仅树木选中时以每秒 18 度旋转的四段金色弧线替代青色方块。未动打火机、手势阈值、菜单和模型。

![秋季动画](autumn.gif)

四季 r1 在启动服务前内存不足退出。增加隔离编辑器 GC、二次释放自身工作集和等待时间，保留 6 / 5 GiB 启动门槛。运行 python live.py season 2 和 python live.py willow 1（脚本在本报告目录，工作目录为项目根），随后运行 python verify.py。最低可用内存采样分别 3.99 / 4.28 GiB。evidence.json 含原图、执行日志和输入哈希。

BridgeStereoFusion 至 ParkTree，隔离 CPU YOLO OIV7，重复公开 Miti360 双目固定图，236 / 128 回包。000003 有树但漏检，用于模拟丢失。模拟手和头姿，丢失时检查选中标志隐藏，恢复后逐次截图检查四段光弧及角度变化。对比 canopy-distance 四季 r6 同名透视图，夏季、春初、秋季第 14 帧亮青像素从 752 / 752 / 756 降到 0 / 0 / 4，树根区域暖色计数见 markers。已看 comparison、regression、夏季、主相机春季和秋季 GIF 第 13 号解码帧。冬季与柳树正交截图仍有菜单遮挡，主相机春季菜单贴近环左缘，暗背景光弧偏暗。未验收 Android、PICO、生产权重或真实手势。

HCI eae26868f857a7607a9fa2973fe9bc88c0260740。两次运行各检同一组 32 条定步长轨迹，boundary.tsv 列为方向、毫米、毫秒、无参规则次数、乐园规则次数。3 cm 步长下 35.29 ms 双向各触发一次，35.4 ms 乐园不触发，41.667 ms 约 0.72 m/s 同样不触发。4.5 cm 正例在所测间隔均单次触发。旧 r5 无瞬时速度，无法确定当时实际原因。另用 swipe.tsv 验证实时模拟横挥逐样本一致及触发速度，四季 4 次、柳树 1 次。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  4b7019425366e3b83711aeb79a1d5954fe4b078de67992a41cda6d4283a56094
- Reports/canopy-swipe-20261221/autumn.gif  6596cf20b7b6f07c0f13ce3dad8f5c2d6b3176eb8661a45773fc9adad8eb86b0
- Reports/canopy-swipe-20261221/comparison.png  3d3c6ceff5f5e6f123a0d60e6ae6b73e4d4f23cc550e794279e61548a6b9fc6c
- Reports/canopy-swipe-20261221/evidence.json  6518056f88f08d27ac71cc586dcc52d7e208f09c7eac79dc44f339d4987b8b85
- Reports/canopy-swipe-20261221/fall.txt  c6a2ef9114c2b85e27ca048f9aacbc6744fb3ac3978e23211b4c35b33067f328
- Reports/canopy-swipe-20261221/gust-motion.txt  4b111da75edf584323d56ddff96683a45154550b3062d37e10b68068519ef65e
- Reports/canopy-swipe-20261221/live.py  1aff5e5d9d431938e6828245b208e21f2798d2ce3160444d219cde1dd4b7b44b
- Reports/canopy-swipe-20261221/orbit.txt  bd765222b60450a62341325a1ee6a297d6ba62ac1763edf3f573c6fd064f46c1
- Reports/canopy-swipe-20261221/regression.png  ad1eb96d39ac085eb523266f73fe88e63f6a65358f65e743d10409d47a3999ec
- Reports/canopy-swipe-20261221/run.ps1  48b742d536304234d6cb8880ed5224703cc8cc23f4f7d5f61bf36d24e551e859
- Reports/canopy-swipe-20261221/season2-foliage.txt  d77b4e6de03be9ac13aff5cbded5a149fe38ee4efd58e52e5d5592783a35bfb6
- Reports/canopy-swipe-20261221/TreeLive.cs.txt  5a7f06d404913c4eaf54d2701526dd0beaf094999e8c878e66d93d281dc5dcd5
- Reports/canopy-swipe-20261221/verify.py  2fd522dccec8389e347f0708a0d96a4fbf2717b6b560b516a21053d3cce1d776
- Reports/canopy-swipe-20261221/willow.cs  5f7d2748bc8efe931b4071b9f50d46a0a735250e7d1afea7e6b7c175c9757858
- Reports/canopy-swipe-20261221/winter.cs  ebbd36555c30466282726906cecb9d9e5622180f6b699e597b160c8e9ebcf90e
- Reports/canopy-swipe-20261221/winter-gust.txt  2a6519d92d64d0312179c19fc127fb78740d4e2fecc45f37d56dfbfd745ea405
- Reports/canopy-swipe-20261221/main-spring.png  752f5fb89ecbc7dc10ad119c85919251fcbc2c133dfca9c256088fd9590d9697
- Reports/canopy-swipe-20261221/season2-focus.txt  d8c73ec9cb7be7c5e52cb70b950c827c48c15611a704091a4917eb3b974d0812
- Reports/canopy-swipe-20261221/season2-gesture-timing.txt  f929b73dc2a566f6b14ad4e3c9878887ad8fe897d46c11aa4b1c2537c8e4354b
- Reports/canopy-swipe-20261221/season2-public-picf-chain.txt  69dba3f3c4f01b0d57ef5ecac29bbc7ec87520f416452bdc29f520e2c3cc2898
- Reports/canopy-swipe-20261221/season2-result.txt  9d968cf1d21ee45109616ad949d036b26921a3273efc348d3b6d7b17462cb5cd
- Reports/canopy-swipe-20261221/season2-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
- Reports/canopy-swipe-20261221/season2-swipe.tsv  6ce672e2656d0cbb587830b0c79369e533376e669a47d754d3b3557cdd312d37
- Reports/canopy-swipe-20261221/season2-ring.tsv  04583cde2583ccb48562d17c97504d152da50480d092e0cd49ba94f599f02f9a
- Reports/canopy-swipe-20261221/season2-boundary.tsv  d230632d2df36bd114e695a15de250d7628c18387e9713ca7e0bcdfe7597f521
- Reports/canopy-swipe-20261221/willow1-focus.txt  d80c92ccf0757f940fac7b66decdf4f44aee575bf13758426a75fcd986b9d5c8
- Reports/canopy-swipe-20261221/willow1-gesture-timing.txt  d6dad764ad597e2609999ae1b429f328c05352ae003630088f5b0ef01b19a187
- Reports/canopy-swipe-20261221/willow1-public-picf-chain.txt  6059183241741b3a19465397d14ddaea84ff6b99d75ae4a68c8764a6a8088bc3
- Reports/canopy-swipe-20261221/willow1-result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/canopy-swipe-20261221/willow1-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
- Reports/canopy-swipe-20261221/willow1-swipe.tsv  a8439a878e5a173450a0b1b196b360233b1eed95026d36dae660409894a2e4ec
- Reports/canopy-swipe-20261221/willow1-ring.tsv  465acec5871ae07d8a5b5d93cb07e83792eda6da969d860a09ba1d78be812b12
- Reports/canopy-swipe-20261221/willow1-boundary.tsv  d230632d2df36bd114e695a15de250d7628c18387e9713ca7e0bcdfe7597f521
