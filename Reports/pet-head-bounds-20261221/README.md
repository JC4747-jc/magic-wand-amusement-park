# 宠物接触与检测框 · 2026-12-21 18:46 +08

基线 ea73167117cae4d5cf68261b007c92f17763aa89。头位候选取图带额外边距。服务和 Unity 都要求左目鼻尖属于本次识别框，左上包含、右下不包含。框外更新撤销接触。重叠框内仍可能混淆，保存场景的可选头位端口仍为零。

- v1 原始客户端连续接受 3 个框外点，control.txt 记录失败。v2 加边界后喂食正例缺少梦境。v3 补开梦境，v4 诊断发现断线接收器逐帧清空直接注入的实体。v5 仅在合成 Pet 探针期间暂停断线接收器，复位后立即恢复。两只 Cat 为合成观察，向实际 PetStereoHeadClient.Poll 注入已完成的请求。14 项通过，包含四边、三次确认、失效、切换时延迟回包隔离、旧位置拒绝、重新确认后距头 20 cm 拒绝和头部喂食成功。见 head.txt。
- verify.py 5 核对 android-reselect-20261221 的 1860 项与后续控制器、界面和客户端改动。Bridge 菜单六场景、七组 28 次虚拟手势及状态通过。已看 Pet-motion.png，描边、气泡、消散和爱心可见，主体偏小。最低采样可用 4.87 GiB，1840 项恢复。日志在 Reports/park-bridge-routes-20261122/pet-head-bounds-20261221-BridgeRoutes-v5，原图在 D:/MagicMRSourceCandidate/20261120/.codex-tmp/park-bridge-route-checks-pet-head-bounds-20261221-BridgeRoutes-v5。
- 独立运行 service.py，使用本机 AP-10K ONNX 与 bridge-live-pet-runtime-head-20261123-v9 原录制样本 30–32。5 个协议测试通过。独立 TCP 服务三帧返回的坐标与视差均与历史值完全一致，约 93–94 ms。详见 service/result.json。未做双宠物同框真实推理、正式权重验收、APK 更新或头显验证。

## SHA256

- Assets/Scripts/Perception/PetStereoHeadClient.cs  b035bce984b905febf6e36954d86735f918f4c709031f8eacd7a8c2651a32328
- object-detection-demo/pet_head_bridge.py  2a2604533d5f92c3d7d8a53238efa56eb57ecd0789a5cb13de2dcca25c68919b
- object-detection-demo/test_pet_head_bridge.py  9671b9f5ebb9a4289c5fed4a63a22867e026d2e2c646859a6fe7311323460e5a
- Reports/pet-head-bounds-20261221/service.py  57f78a1e25d2537c8bf19c248acec3b24322fa5262eef6d8464042ae623cd371
- Reports/pet-head-bounds-20261221/service/result.json  8340b651f6899493abcf6bbfeaa2f4b42e7a268f67a21b9801332b49c1664071
- Reports/pet-head-bounds-20261221/service/protocol-tests.txt  aaadf59f98603825637bd27a1c82e5c3d4ba27ee7ede0f9c7aa2301ada99c86e
- Reports/pet-head-bounds-20261221/protocol.txt  ac791266d2f8334dea65c7960929d6e7bef85f2dac025272f3d9b7dbcb367c57
- Reports/pet-head-bounds-20261221/control.cs.txt  de4b2ad6e51114c6f74c30d0ce09e30a1d7152fc4523b27d308fd6090ab10832
- Reports/pet-head-bounds-20261221/control.txt  812dc2e387c94e207705f33fda264bfb31f4f391ecd15af85fdb76fffe54c6aa
- Reports/pet-head-bounds-20261221/head.txt  1e0e994909a4cb6b45a35af754fe98620dbd6f1d3e767891d7c844d00ca67335
- Reports/pet-head-bounds-20261221/run.ps1  ad299d3586f78deae073c8c55ddaacddd11540fd4288d1d3cf686c822f6f48c3
- Reports/pet-head-bounds-20261221/routes.cs.txt  ca822c4887e45d90fce7106155e01b471eb7a9faf3246601cce6c59462c82e74
- Reports/pet-head-bounds-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/pet-head-bounds-20261221/verify.py  700136c8bcaa7594521623c11f2182fa50ce2932bb3e8ea72ddbc053620459d8
- Reports/pet-head-bounds-20261221/overview.png  94984d587847c0c855839cedc12868ddf2ddcc7a2b027d3ca5ef9f281727c882
- Reports/pet-head-bounds-20261221/evidence.json  81d2ee9b09c9b21154462c08962e136f9ef4994716696df835fa9f9e327bfd36
- Reports/pet-head-bounds-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/pet-head-bounds-20261221/mark.tsv  4e94d8382a1e4e9062b4ae11cd87f7f51630a64075fbcbd57ed61b7dae318845
- Reports/pet-head-bounds-20261221/mark.png  2309d0d03f56a04099f2b1e93b04476b2f367b12a8eb4dbfde76b8d14f6489f9
- Reports/pet-head-bounds-20261221/matrix.csv  5b81735670b0dcbb7d205083297ec9ffeeb6cc0d8d1bd4f9cd82a2670662fcd7
- Reports/pet-head-bounds-20261221/casts.tsv  33e553491cd12c8217a4e12bfe884ec14224c52a128997845217b8550a0462e4
- Reports/pet-head-bounds-20261221/states.tsv  4955fcf277aa6de7f5020916dc14a6c439c41778dab143e533bf8e6dc036a407
- Reports/pet-head-bounds-20261221/routes.txt  c4ce0cfd81c30f884b94e9a15004f900792511b6920e5c221f874938ac8841a9
- Reports/pet-head-bounds-20261221/samples.tsv  83eb8c5bcba63caa0e25e00ffec9f6f6bd9aef42dae25c581044a513ea45cc8a
- Reports/pet-head-bounds-20261221/Room-D-end.png  b951b577b2a8f6dfe614c3cccfc27ed543cd78d40385a7b39c4a3a5f28c54ed8
- Reports/pet-head-bounds-20261221/Room-loss.png  ce158793b45e97d471a4d968f4f1e77215639d28e0bd8bd5958da1a78d2f08ad
- Reports/pet-head-bounds-20261221/Willow-C.png  dc040f8c8e745e600c76aaf463594c16d624d890d6b2923016957462cdb8ea4b
- Reports/pet-head-bounds-20261221/selection.tsv  2674e62f2324aa1cf1f0dbb08371a398448299d136eb9321d57f7a0b5a35bbde
- Reports/pet-head-bounds-20261221/Tree-motion.png  b250756ec3c7018e38cc0e82511f808daedc75bb516e9081de86899b38422a8b
- Reports/pet-head-bounds-20261221/Bugs-motion.png  c8eabf2ff648458967fdb01275507a04dcef6ced5fd9c440f841c1b12c30553f
- Reports/pet-head-bounds-20261221/Statue-motion.png  d863fad6f56dffe0877d83215111ef955ff5b3a635480e069adc10bfc9e85138
- Reports/pet-head-bounds-20261221/Room-motion.png  bc13fd924199b50e22f098d37bf43ed1f2923c9bd75c7955174e4e58f0f65387
- Reports/pet-head-bounds-20261221/Plant-motion.png  267aec0669546d0c9575965251dec032d91496b776acfc505bf9633b79ffc21c
- Reports/pet-head-bounds-20261221/Pet-motion.png  719fc62bcb54d42e17c5c83818c624669bababa5ed80b57660b7f1729b5e3d62
- Reports/pet-head-bounds-20261221/Willow-motion.png  04f814f1480161a59b9c0df8a70f3d9caae9863b39529aedce4d6a31f6dd1955
