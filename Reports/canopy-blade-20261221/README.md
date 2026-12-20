# 春夏叶片与树木选中光弧

2026-12-21，发布父提交 ad77bc1297cabcab30bffd460c987d908a3d2055。Unity 及服务输入以 6507c7832a586fa926d9bccbd65e4bf6dd10c46f 的 1858 项清单为起点，覆盖 ParkActor.cs、ParkFeedbackMeshes.cs、隔离编辑器检查，增加测试适配器和 meta。核过 1840 项还原。未更改检测器、权重、手势、菜单或飞行轨迹。

![夏季同机位，左旧右新](summer.png)

叶片改用缓存的闭合曲面，包含叶柄、折脊和尖端。Unity 两次导出的 blade.tsv 一致，98 顶点、192 三角形，逐面检查面积、反向配对边和正体积。春季 16 花瓣 8 叶，夏季 24 叶，秋季银杏和冬季零叶保留。光弧增加线宽和颜色亮度，春夏近景和春季主相机树根暖色区域 RGB 中位数由 111/76/21 到 199/139/48。区域计数含同色物件，不代表设备亮度。对照来源为 canopy-swipe 四季 r2。已看夏季左右对照、两组拼图、主相机春季和秋叶 GIF 第 13 号解码帧。特效检查相机统一排除 UI，主相机保留菜单，左边缘仍轻微遮挡光弧，详见 main-spring.png。

从项目根目录用本目录 live.py season 1 和 live.py willow 2 依次运行，再执行 verify.py。打人柳 r1 连续宝箱遮挡测量时第 94 帧定位过期，r2 将正面和上方两次遮挡检查拆至不同帧，等待新回包，保留原时限和 7 枚金币双视角逐枚可见性检查。验证结果见 chest-coins.json、evidence.json，含测试与失败日志哈希。

BridgeStereoFusion 至 ParkTree，隔离 CPU YOLO OIV7 与固定 Miti360 双目图，四季 235、柳树 134 回包。000003 的漏检用于失跟，手势和头姿模拟。最低可用内存采样 3.78 / 3.96 GiB。每组复查 32 条横挥定步长轨迹，未验收实际手势、生产树权重、Android 或 PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  9d831b85ca366c2a49c062d8cdb94e4d7b8c6c845a1815d2f0a902a73677b799
- Assets/Scripts/MagicMR/ParkFeedbackMeshes.cs  cdd9bb60ded29d86998b3bcaf462a7592a9cf0ca06319ae30259b521ef0714ff
- Reports/canopy-blade-20261221/autumn.gif  cd0aad52cfd9ed8823ff5dfbd594bdc9d84e19968500fe599a31eced6202a76c
- Reports/canopy-blade-20261221/comparison.png  3e95e6093fa613efd3399509cb1a9486925e7a1019605c93fa16a22691472479
- Reports/canopy-blade-20261221/evidence.json  0a83940e691e211c607f9bdbbfac020a7429b57ba0fe2536e743801465331476
- Reports/canopy-blade-20261221/fall.txt  5b27d2cfd640a9bbd859f4e80cf8f840d0a9d01646ff1896452d9e0573e4d383
- Reports/canopy-blade-20261221/gust-motion.txt  468e01eae6fd2a4862c16e5133dea0aa26d05f9e1a04a73ec50fa20796321060
- Reports/canopy-blade-20261221/live.py  1aff5e5d9d431938e6828245b208e21f2798d2ce3160444d219cde1dd4b7b44b
- Reports/canopy-blade-20261221/orbit.txt  42b3fd889ba6d74ed6463800f05a04d33b672702faafab436a512ab41d414899
- Reports/canopy-blade-20261221/regression.png  821f6a9176b11b5ca1277fadac2eb0b86549b6658996cea6cea5fe0441ecf54c
- Reports/canopy-blade-20261221/run.ps1  2f6741831e9638f0d275f023310dc8a2fc6f65970acec1e364ab3530fb0576e4
- Reports/canopy-blade-20261221/season1-foliage.txt  d77b4e6de03be9ac13aff5cbded5a149fe38ee4efd58e52e5d5592783a35bfb6
- Reports/canopy-blade-20261221/TreeLive.cs.txt  5a7f06d404913c4eaf54d2701526dd0beaf094999e8c878e66d93d281dc5dcd5
- Reports/canopy-blade-20261221/verify.py  90880d8cc4d2d49342f6f2329567a89b041ca8f3ef4724b3d0b48dbed4a62eaf
- Reports/canopy-blade-20261221/willow.cs  cfd4d1ff0ccca8b8c9292b2322eb9e300013a05251b4e0a353fd35802b2056fc
- Reports/canopy-blade-20261221/winter.cs  32202cee6ebe1b1d371e38a4c497c8568507d73a996c7a41cb614ae6bd94be9c
- Reports/canopy-blade-20261221/winter-gust.txt  2a6519d92d64d0312179c19fc127fb78740d4e2fecc45f37d56dfbfd745ea405
- Reports/canopy-blade-20261221/main-spring.png  5e7166554e8f17ffa9c3e50a7d527b7d10fe869e024909df94ed810652943030
- Reports/canopy-blade-20261221/summer.png  2bf9a25dc742d2cbc49e8d7572f607ca9b49f5cb939243ea85c166fd31dffd13
- Reports/canopy-blade-20261221/blade.tsv  365984b7f8e5fde8cf8b90d3434d2455736e34d1ebc26287770c55aa62e43144
- Reports/canopy-blade-20261221/chest-coins.json  37beed95b8d4011d4477c811fb7fe84b8373aff303759445de76737c7803155c
- Reports/canopy-blade-20261221/season1-focus.txt  d8c73ec9cb7be7c5e52cb70b950c827c48c15611a704091a4917eb3b974d0812
- Reports/canopy-blade-20261221/season1-gesture-timing.txt  04da206a58d1c205d33092ef0696dee55b81415a683d87468e400a4a0f2d7ef6
- Reports/canopy-blade-20261221/season1-public-picf-chain.txt  397ef1eee7a441e321f12d5b5ccab4b91ad5fd4e17a69a4cae79cc8320404c0b
- Reports/canopy-blade-20261221/season1-result.txt  9d968cf1d21ee45109616ad949d036b26921a3273efc348d3b6d7b17462cb5cd
- Reports/canopy-blade-20261221/season1-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
- Reports/canopy-blade-20261221/season1-swipe.tsv  2cb148883dfc201620d2da9dea835682439c07f1a2f1611f0f3ff4c70ee1095d
- Reports/canopy-blade-20261221/season1-ring.tsv  37329acccb6ac3ff71cd17f1ec79e20b18737cbd104fa01a4e6d5c8c0c09deee
- Reports/canopy-blade-20261221/season1-boundary.tsv  d230632d2df36bd114e695a15de250d7628c18387e9713ca7e0bcdfe7597f521
- Reports/canopy-blade-20261221/willow2-focus.txt  d80c92ccf0757f940fac7b66decdf4f44aee575bf13758426a75fcd986b9d5c8
- Reports/canopy-blade-20261221/willow2-gesture-timing.txt  f4bcc1b3f3ee83cb7c37671c6337674cc1650af6c9910bdf2833ae8872eb71c8
- Reports/canopy-blade-20261221/willow2-public-picf-chain.txt  80479bd1ad0bc1c693aaf8c1e005d30ca58ac6c15d86f3f0361e040fbd59ec21
- Reports/canopy-blade-20261221/willow2-result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/canopy-blade-20261221/willow2-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
- Reports/canopy-blade-20261221/willow2-swipe.tsv  d2cfe2cf12849865723fd8aec93520ee9fa667db5a047fef77e972ee7039bba2
- Reports/canopy-blade-20261221/willow2-ring.tsv  6a8f53cb8483e8c4b8f48dbb6fd6d884941b10d95be46b9e7870bd58c104c04f
- Reports/canopy-blade-20261221/willow2-boundary.tsv  d230632d2df36bd114e695a15de250d7628c18387e9713ca7e0bcdfe7597f521
