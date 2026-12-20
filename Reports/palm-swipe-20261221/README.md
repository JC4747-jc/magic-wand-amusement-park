# 四季树连续张掌换季

2026-12-21，父提交 3d0a4a69b3ba12fae36a99c98bdea37784e5baf7。ParkController 启用最近 0.45 秒内最多 64 个样本的滑动窗口。保留 10 cm、0.1 秒、平均速度 0.55 m/s、直线度 0.85、横轴占比 0.9 和 0.35 秒冷却。去掉最大单步后还需移动 3 cm，避免定位跳变误触。打火机使用原无参路径。此改动作用于乐园各场景，本轮场景验证只覆盖四季树。

HCI 分支 eae26868f857a7607a9fa2973fe9bc88c0260740 的 SwipeGestureDetector 与 StudySpec 使用右掌相邻帧速度 0.85 m/s、XZ 比例 0.65、冷却 0.5 秒。此次只处理持续张掌的起算问题，上述阈值与方向定义差异仍待全线路核验。

Unity r1 用固定 MITI360 双目图、研究用 YOLO 权重和模拟右手。BridgeStereoFusion → ParkTree 共 253 回包。season1-palm.txt 各列为 Hz、方向、旧规则命中、新规则命中、总数。两方向各停 0 到 1 秒，按帧枚举，1 m/s 横挥 18 cm。旧规则共 200/366，新规则 366/366。36 组抖动、慢移、跳变、竖移、中途重置或断帧均无事件。此结果仅代表这些轨迹。

season1-stroke.txt 记录连续两次换季的阶段、样本序号、时间、掌心横坐标、张掌与事件。两次均第六样本触发，静止期间未重复。查看秋季与撤销后夏季审查相机图，可见橙绿变化，左下菜单遮挡部分树干。未验收头显、安卓包或全场景。资源采样最低可用内存约 3.45 GiB，已核对隔离项目恢复。完整输出在 D:/MagicMRSourceCandidate/20261120/.codex-tmp/miti360-hci-season-palm-swipe-20261221-season-r1。

## SHA256

- Assets/Scripts/MagicMR/ParkController.cs  5925e225eb9d51f6ff66a9c8404bf0199faee2e882ebf8e754285c65700281dc
- Assets/Scripts/MagicMR/TabletopGestureRules.cs  44bd12b26e9c530fd13fa48291cb9a464e8452f1397a89cddeb43c9cfafb4165
- Reports/palm-swipe-20261221/live.py  19571ae046b6163a064f3269fbb970e0f94a2c21811863ffd184ea786b6e20e1
- Reports/palm-swipe-20261221/run.ps1  65edc8f1affd6a862eea1e97cfb3e360cc6e3fd06fb190e26b47cea69a1aa685
- Reports/palm-swipe-20261221/TreeLive.cs.txt  63529a8cfbcdcf8792b5d687deb6e2cc754e9674d94e758f6d1da556efb29a99
- Reports/palm-swipe-20261221/winter.cs  addc23f4fd9b52c7cbadbd2b52730283d43809d15596a6432383be924356ecb4
- Reports/palm-swipe-20261221/verify.py  87b6819371129e6f7da0fe0b637b9220b4fdf3daab52eb803e54315c423f24a2
- Reports/palm-swipe-20261221/evidence.json  45bc068c92261b81caf6e11aec02a6cefd4d8380ef614ecfe8004cb676f62c3a
- Reports/palm-swipe-20261221/season1-result.txt  ee2c61ff7c621a8c899ec7660ec40818c08350aba1e648601ed1b82b088c98ac
- Reports/palm-swipe-20261221/season1-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
- Reports/palm-swipe-20261221/season1-palm.txt  2e54bfabf37305bb15b3e7562aa43606a93897cac086b574b90db748a6f99931
- Reports/palm-swipe-20261221/season1-stroke.txt  63fdda7ad32f0673fecde8d17d1dfa92871afa5b3de5032891bc07b63d15feb3
- Reports/palm-swipe-20261221/season1-chain.txt  33618889cfa26eda05fd1276be35282ed420d14ed89287a0dd5d618676d28f9a
- Reports/palm-swipe-20261221/season1-chain-autumn.png  384f073160c8905d064116ffe684e1ac03d88535c10c246ad574097c08ef7636
- Reports/palm-swipe-20261221/season1-chain-summer.png  0ad9395432e4e0a1956074ed6c5cec029b6dc2a991a140ee280760a4c97857c3
- Reports/palm-swipe-20261221/season1-gesture-timing.txt  29ba5e95afa534c279f26efb16a030f3aea9dc94b3d1cd741fa626117cbf5270
- Reports/palm-swipe-20261221/season1-focus.txt  d8c73ec9cb7be7c5e52cb70b950c827c48c15611a704091a4917eb3b974d0812
- Reports/palm-swipe-20261221/season1-foliage.txt  d77b4e6de03be9ac13aff5cbded5a149fe38ee4efd58e52e5d5592783a35bfb6
- Reports/palm-swipe-20261221/season1-gust-motion.txt  9778e4814a116179f83e2a0a4fb21b7575b08832c3b86ebf84654865a1422958
- Reports/palm-swipe-20261221/season1-winter-gust.txt  2a6519d92d64d0312179c19fc127fb78740d4e2fecc45f37d56dfbfd745ea405
- Reports/palm-swipe-20261221/season1-early.txt  3118d62f0a499355db41b6f65a46d995d36e1df2b6d3479fec1823583e221ff2
