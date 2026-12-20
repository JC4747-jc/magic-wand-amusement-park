# 四季树 · 冬季霜色与连续换季

基于 0eb1a481a3b79430e25ee6723694e2d140c128ce。仅调整四季树深秋后留在枝头的叶色，按季节进度 2.55 到 3 平滑从橙色变为灰蓝色。冬季覆盖参数仍为 0.025，春季使用原有返青曲线。未改手势规则。

已查看[冬景](season2-06-winter.png)、[秋景](season2-chain-autumn.png)和[撤销后的夏景](season2-chain-summer.png)。与[上次冬景](../winter-undo-20261221/season3-06-winter.png)比较，800 方图顶部 550 行的橙色像素由 5130 降到 0，冷色像素由 0 变为 5110。统计仅用于检查色彩方向。正交检查相机中菜单仍遮住部分树干。

在春风尚未结束时开始 C，夏季过渡到 1.14166 时启动第二次 C，进入秋季后两次撤销分别回到 1.25 和 1。旧粒子池全部停用。r1 从持久张掌直接横挥，样本 6 对照触发但生产未触发。对照识别器此前被单独重置，不能据此判定生产手势错误。r2 保留双方连续状态，横挥前送入指向姿势再张掌。持续张掌直接横挥待独立核查。

BridgeStereoFusion 保存入口、Miti360 固定双目图、研究用树权重和模拟手。r2 核对 253 个回包，六次 C、四次 D，1860 项输入和 1840 项恢复。verify.py 2 依赖原始隔离工程输出与运行日志。未验新版 Android 和 PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs  34c294ced22a60c737ac05f735a38bcdd52f91538b01eff35c054b3a0ef3ee85
- Reports/winter-frost-20261221/live.py  17191290f6204beebb218b0dad9e9f68d4cb9ffb5762733fcbeabc75a484bbe2
- Reports/winter-frost-20261221/run.ps1  0cd698f07783eec6689a99349114c1380512a05ee1ca11212a0be350722d77b4
- Reports/winter-frost-20261221/verify.py  68e6282c13105f1f4b217637c3f0d40b3ded45e2a899fe0771f6bec434ffb09d
- Reports/winter-frost-20261221/TreeLive.cs.txt  5a7f06d404913c4eaf54d2701526dd0beaf094999e8c878e66d93d281dc5dcd5
- Reports/winter-frost-20261221/winter.cs  bb21cb154c8ef9112df38db73d2a840ae127ed1456b53e2f8c44736f1bd1f496
- Reports/winter-frost-20261221/evidence.json  0e106780e126bec5ca6147660b40cadae6cf3bb77bbf3bca0dbeb6b5a8d0a8a3
- Reports/winter-frost-20261221/season2-06-winter.png  324cefe5061acb9de716da740db429c5286f790d6c37145c6176ffd4f09dce3c
- Reports/winter-frost-20261221/season2-chain-autumn.png  aed6a2a8a0e4f57a6687b2c5c3c37622354a78a6fce26847e84453929b4fe33a
- Reports/winter-frost-20261221/season2-chain-summer.png  86914db6d038f1a8eef50c7d2e4656b6bef71a0454e845521067d60d4ff4042b
- Reports/winter-frost-20261221/season2-chain.txt  f5fb78de408bfa3078da14c8aca7e73b9f5c76ec904d57f87ca24f1940157e03
- Reports/winter-frost-20261221/season2-early.txt  910cd3d8d2e5e9b4736a8a3abf5628cb7642da7b7ee6fc2c277eb7ae822bc489
- Reports/winter-frost-20261221/season2-result.txt  9d968cf1d21ee45109616ad949d036b26921a3273efc348d3b6d7b17462cb5cd
- Reports/winter-frost-20261221/season2-focus.txt  d8c73ec9cb7be7c5e52cb70b950c827c48c15611a704091a4917eb3b974d0812
- Reports/winter-frost-20261221/season2-gesture-timing.txt  143355506ebe01751114d82e736b212842131bace3157810ba437b08a03759ed
- Reports/winter-frost-20261221/season2-gust-motion.txt  2f97a22edd435f65fc59cb15ba6e39ba4c054cca2e68a5c99c5d6aaff5e44e0c
- Reports/winter-frost-20261221/season2-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
- Reports/winter-frost-20261221/season2-winter-gust.txt  2a6519d92d64d0312179c19fc127fb78740d4e2fecc45f37d56dfbfd745ea405
- Reports/winter-frost-20261221/season2-foliage.txt  d77b4e6de03be9ac13aff5cbded5a149fe38ee4efd58e52e5d5592783a35bfb6
