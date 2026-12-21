# 树木定位按帧和实例确认

2026-12-21 17:03 +08，源 mr/jc a84cdfeb00d59dd372f82a5345b82c494aea1d25。ParkStereoReceiver 检查同帧重复编号并跳过这些编号的所有框，其他编号正常处理。ParkController 在接收完一帧树木定位后清除当帧未定位实例的暂存偏移，保留原有短暂漏检宽限。只处理已进入空间定位的回包，无法阻止两帧均给出相同错误位置。

## 对照范围

Unity BridgeStereoFusion 重复 Miti360 公开双目图，隔离研究权重 CPU YOLO。r1 在进入多目标测试前 Lost live Tree，原因未确定。加入失败时的帧号、状态和延迟记录后，r2 原版与 r3 改版使用同一测试脚本，保留原超时。verify.py 3 2 核对两轮输入和原始回复，r3 主链 149 帧，失追帧 6、48，另测远景、偏移与大跳变重选，最低采样可用内存 3.93 GiB。已看 sequence.png，失追时柳树隐藏，恢复后可见，印记和七枚金币可辨。印记特写边缘有橙色弧形，未作美术验收。

末段专测接收逻辑。将新回复中的一个框复制为模拟 ID A、B，模拟相机偏移和 240 毫秒观测间隔。头手模拟。并非两棵真实树同时被 YOLO 识别。对照 before-identity.tsv 与 after-identity.tsv，位置单位为米。

- A 偏移 28 厘米，仅 B 可见，A 再次偏移。旧版 A 移动 26.61 厘米，新版保持原位。
- 同帧 A、A、B。旧版 A 移动 26.61 厘米，新版 A 保持原位，两版 B 均从 32 厘米更新到 28.2 厘米。
- AB 后 BA，两个实例分别确认。空帧清空跟踪与暂存，保留原选择引用供恢复。60 厘米大跳变仍解除选择。

r2、r3 原始数据位于本机隔离工程 .codex-tmp/miti360-hci-willow-tree-identity-20261221-willow-r2 和 r3。上一 Android 包尚无本次两处改动。生产树权重、真实多目标与 PICO 待验。

## SHA256

- Assets/Scripts/MagicMR/ParkController.cs  c36c6ab81f6af51faa68fe04085e1532cf04467c35408df153d59c5d33de3d77
- Assets/Scripts/Perception/ParkStereoReceiver.cs  436795c005a0ec5e9e0118a929e0e7cd44631076f62249fa10572136c98550c0
- Reports/tree-identity-20261221/live.py  e8066a4145409156d6dcf491289a4f6fb38a059c9a76f254af74263e64d285cb
- Reports/tree-identity-20261221/run.ps1  da3dc03ca7511bd4fa0e6565c82811221133de9c3cf4a05815f4a1052506e7fa
- Reports/tree-identity-20261221/TreeLive.cs.txt  d16ed4aa0fea33727267afefd1dafbccdc274981527ff991c79804137fd84272
- Reports/tree-identity-20261221/willow.cs.txt  090bc573ec3c07086f9904a4d17db9d42f7fa8fed72e01d58c415d36151df0bb
- Reports/tree-identity-20261221/verify.py  79f72f4dc35d64cb3f2d2108fd02ff89bb36f7741eb052c9ec7528be47520d78
- Reports/tree-identity-20261221/evidence.json  20d5c418b3d8bd2eceaea46c223420e83aeeaded564a7386fdd79eb821ba768d
- Reports/tree-identity-20261221/before-identity.tsv  4af7c319d468433f93c5d64ef6963670bb765a34edf5474f105bb4b76cce4cc8
- Reports/tree-identity-20261221/after-identity.tsv  9a594b22ec99c9bf581101635dfdc9e8654fc0105b888eac3fe33a9192e51db7
- Reports/tree-identity-20261221/after-jump.tsv  201d1aa92cf427f56b74bed44c26bbf34df110361d8c29ed3ecf10f8310dd821
- Reports/tree-identity-20261221/before-jump.tsv  bc98f28e5fcea43ef3b8e023f4ea3a2186012f33184398636c89c5480773b837
- Reports/tree-identity-20261221/before.tsv  01746d1f09885bc09797665ac5a3b30154810a973f464a850112103ad70b6000
- Reports/tree-identity-20261221/after.tsv  b8744fb00ce8b64993b159e886388f6046725c1c588acdd5842c91399db286a2
- Reports/tree-identity-20261221/pairs.tsv  b10cdcb53908c6100adfbe846e21b4b1229748c37e16ce60f794f86d9d3c129d
- Reports/tree-identity-20261221/pairs.json  012f99835fefdc3b5f1bbf364514092167f33a93a9f3034820ce02ba7fa274df
- Reports/tree-identity-20261221/result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/tree-identity-20261221/loss.tsv  958be8c25e8bcf6f15800b3d501aeee52474f84edbd6f517722477da9d6048f5
- Reports/tree-identity-20261221/sequence.png  7021c960c82a67845af227798eeec021ba78b7c74749f865e5b864cfab4061e5
- Reports/tree-identity-20261221/willow-motion.txt  468c5451da0251aecc061349e444d0dfec44a990c2489cd20a461ada66117aca
