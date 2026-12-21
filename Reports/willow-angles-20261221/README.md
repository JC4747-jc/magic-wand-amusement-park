# 柳树斜视检查 · 2026-12-21

基线 0fad9a0ca10122e4a7f7edceb2682c3423d63bff，唯一运行时代码变化为 ParkActor.NaturalTrees.cs，保留树疤锚点，双弧向头部中心有限偏转。verify.py 2 对照 r14 的 1860 项输入并检查隔离工程恢复。Bridge 六场景七组共 28 项模拟手势与状态通过。原始帧位于 D:/MagicMRSourceCandidate/20261120/.codex-tmp/park-bridge-route-checks-willow-angles-20261221-BridgeRoutes-v1 和 v2。

已查看 baseline-angles.png 与 angles.png。行依次为 35、75、130 厘米，列为相对初始视线水平旋转 −55°、0°、+55°。C 后段临时移动主相机，在同一帧按各机位调用印记更新，逐一关闭渲染器对照并恢复。两轮旋转相位略有差异。右列差值超过 12 的像素由 9、10、7 提至 63、67、73。仍有局部树干遮挡。9 组均超 25 像素，同距离最小值超过最大值四成。仅编辑器虚拟目标，未覆盖连续走动、背面、真实 YOLO、Android 或 PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs  51910c77428d78154b07e6b8b7ca1a98b0c99de6b8b3013def9f1b76c6170828
- Reports/willow-angles-20261221/run.ps1  f8773d80e404c660de836897757c81077a2f62e7f842d59fa7f9e5819430a91b
- Reports/willow-angles-20261221/routes.cs.txt  9e6b67d1107277c1b7fbf6076a6c8e5b7b543952698608847a36cf1d1eb6f24b
- Reports/willow-angles-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/willow-angles-20261221/verify.py  57aa71752f4cfc18cbbc0a49463fed46d4c24f209334ecf1d2f7497583e41dc6
- Reports/willow-angles-20261221/evidence.json  5caf43e4acc07328a0ab45cc5786f278e6a9b2aed689c6b8c7d6d8141c0f72b8
- Reports/willow-angles-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/willow-angles-20261221/mark.tsv  000514d30be87cb87246c669ebce132ea981793e5c50e80ab14efa39d36a3b76
- Reports/willow-angles-20261221/mark.png  c8b1965439df54e8848526cb71475de5b0106c5994b95b10929f7d5358175a36
- Reports/willow-angles-20261221/matrix.csv  f19b043cd09517b0145150648ce2483a91e77a7dc94d9169c19636074cf51142
- Reports/willow-angles-20261221/casts.tsv  ef0ce2a8ae4acde7d24df476c0e74189eaa17af1ae52491d3bed2a193553ceab
- Reports/willow-angles-20261221/states.tsv  6f7729f57a9fe2760194b694df58107836a941fff6435ee795d476c5f076741d
- Reports/willow-angles-20261221/routes.txt  c4ce0cfd81c30f884b94e9a15004f900792511b6920e5c221f874938ac8841a9
- Reports/willow-angles-20261221/samples.tsv  121b085ae4626f94ea66af5909bd6973d7c7b480d0022c6f5a334aa9f5d71b19
- Reports/willow-angles-20261221/angles.png  1f367d99bf6f6ec2bc12bb49ee39109b0b9d1e2c2e4031229fd20a4f5d5e0e2f
- Reports/willow-angles-20261221/angles.tsv  234541a192272dbd39eb2b9454742d6fbd75c152fcdce343f6263022ba9e4920
- Reports/willow-angles-20261221/baseline-evidence.json  b85821298b95aeef145b0b019ea8e8f1256aa52378c2c24e5058f5000e0f8aba
- Reports/willow-angles-20261221/baseline-angles.png  a97a5789bf406a0abc47d1eaea5c62618172e01afc8c3e7d5dd16a935345b5b9
- Reports/willow-angles-20261221/baseline-angles.tsv  84ccf506b1338ac635d4c75eec7556b8cff802a9bdbfbd89974851b1c49c57c1
- Reports/willow-angles-20261221/Room-D-end.png  60daf62907bb590245b2afa048a2ee90e59b0643e7feaf3d469fda3dac3001b5
- Reports/willow-angles-20261221/Room-loss.png  b4a4264f3c77ba9385267311dbbb86f881c7fed7f2a4978a72660c12b0e57552
- Reports/willow-angles-20261221/Willow-C.png  89cb6ac7b1f6b600f5991ad13a320c252f713231a258f9eb9189aab7cc5c5287
- Reports/willow-angles-20261221/overview.png  4d245ce43e88ffb49d300c33123f023264ad76c0196ec9213a5b0b085c214ff4
- Reports/willow-angles-20261221/Tree-motion.png  547f27027e369f590def2ddcc5be1388c4ad391331832cfdedd7f175421101ef
- Reports/willow-angles-20261221/Bugs-motion.png  bad9414b4511af90a0454a5e5925b57a709ee23b67c6409ec50507a7b27472c8
- Reports/willow-angles-20261221/Statue-motion.png  1ddb2031c2cfe651c2b0cfdfc35bdf362634f0f9de51203b3efa4e7821498097
- Reports/willow-angles-20261221/Room-motion.png  57eb48a9319d843f8626e45e6e4104c61a4fd9f988858f7632f2072d418ccd24
- Reports/willow-angles-20261221/Plant-motion.png  dc65a84f26e1224607671ce077cb7bb5482af4fa224e3e589c82094df770a0d0
- Reports/willow-angles-20261221/Pet-motion.png  7dc624b3b8bcc50e0488a5d56e6a92148df3af25bbdb1518c96bc359117e5792
- Reports/willow-angles-20261221/Willow-motion.png  f09ce416f0314998991965c2ebbb592be68d9ed6a73e9bc0fa175676e1e47bd3
