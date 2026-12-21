# 柳树远景与出租屋连续施法 · 2026-12-21

父提交 e9d7ce726aaeea9707c63a576fc9710c4cafb772。相对 r14 源 cbc89b7a4fdc51db76d91b7352a493f91a9bd97d 的 1860 项输入，唯一生产改动为 ParkActor.NaturalTrees.cs，哈希见 treeDelta。旧 APK 仅作基线。保留树皮锚点与旋转呼吸，双弧加宽，透视视角根据头部中心距离补偿大小，倍率 1–4.5。

verify.py 2 核对六场景七组虚拟目标，28 项模拟手势单次触发与状态，112 帧哈希，1840 项隔离工程恢复。v2 原帧位于 D:/MagicMRSourceCandidate/20261120/.codex-tmp/park-bridge-route-checks-willow-distance-20261221-BridgeRoutes-v2。耗时 113.48 秒，采样最低可用内存 4.40 GiB。火机暂停。

已看 Willow-C.png 和 mark.png，后者上排正常、下排关闭双弧。768×432 主相机同帧差值超过 12 的像素数在 C 中段、后段、D 起始分别为 104、88、97，旧版为 2、0、2。树干裁切区外均为零。D 命中后印记隐藏。仅测此视角，近距与双眼效果待验。

v1 在 D 准备期断流使出租屋效果消失。v2 补齐准备期静止手输入，D 后再停采并检查恢复。已看 Room-D-end.png 和 Room-loss.png，前者极光雪山、水母、糖果雨同屏，后者三项消失并保留 A 水彩。未验证真实 YOLO、Android 新包或 PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs  76dcd1f6948fc499cb5fece30df576c57fee15d27325319209235c366b18b2f9
- Reports/willow-distance-20261221/run.ps1  6f05aa07b940f8fd62ace06098230da0deed9d51650a09e9e759b6780759880a
- Reports/willow-distance-20261221/routes.cs.txt  6a1dfb8faa316b15b3b34c67f61e871bd3c1de6a96168a3d5b1a1c87e5d39b00
- Reports/willow-distance-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/willow-distance-20261221/verify.py  1f9624f49fa2a556353c0277176863e521555b09e86e93c85f28bb78ac0d6315
- Reports/willow-distance-20261221/overview.png  e74603cfa88e83364ea2e1fe7ffa7a7bb00f9ac55b53c9cd8c4918b2b97f95b3
- Reports/willow-distance-20261221/evidence.json  8ef9f129eb772a1ab81bd253c411c9d6960577534893e014302e5941d1e1d107
- Reports/willow-distance-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/willow-distance-20261221/mark.tsv  d828ab7ad9f9f6050439762a2161382dcd4f3b858ee947d77623ee0f0492948c
- Reports/willow-distance-20261221/mark.png  ee78b9da02e314605e1e326e987374201d2f3908227c2306ca991f388d1ea875
- Reports/willow-distance-20261221/matrix.csv  ff9c6019e8b466f24b13c4f04062c14dcfbbe4a095e383fb9e8be9d8da9cfb42
- Reports/willow-distance-20261221/casts.tsv  c556afdc9a4bb44e8fc20418a1f664df0553c8bc611cf9d20458c2472ee07b3e
- Reports/willow-distance-20261221/states.tsv  677e0529de1bedf5256cc713fd2082fcb1780fba6d6cdcb5a6939342d135a6cf
- Reports/willow-distance-20261221/routes.txt  c4ce0cfd81c30f884b94e9a15004f900792511b6920e5c221f874938ac8841a9
- Reports/willow-distance-20261221/samples.tsv  ba878c5f36022b40825d371dc481fabd9c09d7a938326996c448f413b025af44
- Reports/willow-distance-20261221/Room-D-end.png  f1985c6e338f4c8576a04a176df32c72c7715d6e59cf7522d26befc457c732ba
- Reports/willow-distance-20261221/Room-loss.png  9edf652b87f411d6907ced7df59a92cd3206f51c477d9e0e73c0524c486df368
- Reports/willow-distance-20261221/Willow-C.png  acb8ab8195f37a5b908abfb9b96b3908a92e33ff82a33d9613288698844d03d9
- Reports/willow-distance-20261221/Tree-motion.png  ed7a14d5a1eb2e0c1f4b71f14efeb9e230e0e8c26aa9f708a3546b441d53eb3d
- Reports/willow-distance-20261221/Bugs-motion.png  e2779b48f2c31c7f28d13064eff26386de5a2ae377753aa953db9459e37055b3
- Reports/willow-distance-20261221/Statue-motion.png  d7c527f83b3aa246720c0b93390d06084b980366fce28339fd78155e4a78579a
- Reports/willow-distance-20261221/Room-motion.png  142ea02b2901eb30155ecf0535447a1aa7443299028241fba7ba9e189f944177
- Reports/willow-distance-20261221/Plant-motion.png  be489ee552737fdb2e45a2a81dd03d38dc9942b36ac6f1ee9d6f3f61ce01990e
- Reports/willow-distance-20261221/Pet-motion.png  2d4421d9132f5a285574844d0f96edcd3502c658f361c373c3d91747fa4cc363
- Reports/willow-distance-20261221/Willow-motion.png  ab894103ed571b6a5f67fa1316e5ff12e670bbb45101a3902ce6280f66f1d190
