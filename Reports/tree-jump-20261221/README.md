# 树木定位跳变后重新点选

2026-12-21，父提交 4a6d8929c89f33e8fd8e599223f512b62071faba。只改 ParkController 已有的 0.45 米跳变拒绝分支。当前选中的实体树跳变时清除选择并等待捏合释放，保留原位置。其他树和普通短时漏检沿用既有恢复机制。未改识别权重和时效门槛。

## 回归

固定 000002 图像和原始 YOLO 回包链路，人工将采集姿态横移 0.60 米一次，再恢复三帧。每次确认回包与各自前一帧检测相同，树的位置保持不变。仅模拟不连续定位，不能证明现场换树时的 ID 归属。

- [原版](before.tsv) r1 仍持有选择，第三次有效定位后自动恢复可选。
- [修改后](after.tsv) 恢复跟踪后仍未选中。模拟手指持续捏合不能重选。额外注入一棵相距 32 厘米的测试树，松手再捏合先选邻树再选回原树，松手后可切换体验。只验证控制器仲裁，不代表双近树真实识别。
- 另见[双树深度拒绝](pairs.tsv)和[抽打中断恢复](loss.tsv)。[上轮链路说明](../tree-pair-20261221/README.md)。研究模型、注入双目图和模拟手势，生产树权重仍空。未做新 Android 构建或 PICO 现场验收。

![Unity 抽打失追、重获、印记与宝箱](sequence.png)

图片来自 [DeKUT DSAIL Miti360](https://huggingface.co/datasets/DeKUT-DSAIL/miti360) 地面阶段一，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，校正缩放后合入 Unity 预览。

r2 低于 5 GiB 未启动服务，随后只在等待时分次回收测试编辑器内存。r3 宝箱连拍期间回包过期，改到刚收到回复时连拍。r4 测试在捏合期间检查菜单，补齐松手阶段。r5 通过 164 次动画回包、6 次多树核查及 4 次跳变核查。可用内存采样最低 3.712 GiB。输入清单、回包、日志和控制器哈希见 evidence.json。

## SHA256

- Assets/Scripts/MagicMR/ParkController.cs  0a7ec969d9aa2b3fe9694a2e5a30d3e61caf16aac3ef3a8e835cdf916594d104
- Reports/tree-jump-20261221/live.py  a9a3602c5581b6b371cad1416515ecd8dec6329e57f5df903ba4232dd0384a47
- Reports/tree-jump-20261221/run.ps1  8fa7b170875a6a36fb518724e75fcdd5c168a63360f6ce756153e9d394bc20e6
- Reports/tree-jump-20261221/TreeLive.cs.txt  6399aa5ade4361ffc7f65491984e6aa87c406126cfae43ad99cba64c7fe19d4b
- Reports/tree-jump-20261221/willow.cs.txt  5a947de6cab1cce60844187cf490792f43d6fd95912bb9c3a12952a815913066
- Reports/tree-jump-20261221/verify.py  4792348d7fc374c8053fed4099cdb6145909842c8f661c41eb4884347b856ef7
- Reports/tree-jump-20261221/evidence.json  66604e766008febd72cece929733a93290fef1bd7b9c9b62ea3923613dfddefe
- Reports/tree-jump-20261221/result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/tree-jump-20261221/public-picf-chain.txt  4f0614cd38aacdd9f0ddfd054d4ac7a715034f20b365b3dcce13d6ea27e16d8b
- Reports/tree-jump-20261221/loss.tsv  c16c478686dbb8ef728b2fcf4c40c586c25d373c7386f1282728f128a572b262
- Reports/tree-jump-20261221/willow-motion.txt  e4d64ad628ff2f365bd2740b60eda39c5f69cbbd5fbffbcb7d0dd902380513ad
- Reports/tree-jump-20261221/focus.txt  117f5b63c70cddc25034369d751828de9a09389939c51082b95d3d0954105c22
- Reports/tree-jump-20261221/gesture-timing.txt  017a5e78c575f19c77d80be7e11bfc96cd394e12abb3f91423c5b80ebea63b58
- Reports/tree-jump-20261221/selection-checks.txt  d0cefd5cea059251e61b53a172decd116653ace6b4c7e4416b0dc70b11c7ecb0
- Reports/tree-jump-20261221/sequence.png  a89e5231df918203cca4bc5353214dbae5655dc459588a74a57ec45e85b619c5
- Reports/tree-jump-20261221/pairs.tsv  e927b323d17c713a5b0f407129cf99aba84524f73adf0eb837ed47a6c9852891
- Reports/tree-jump-20261221/pairs.json  03a2df3191014380c573a069a49d995986cd52a288ecd6d9c61335fe9f78882d
- Reports/tree-jump-20261221/before.tsv  27467decaafb2a3434a0786f348a07227912f8275464418dde8eba5247d62694
- Reports/tree-jump-20261221/after.tsv  048221c56e52bdf39678893b66d51a47dbdf93b841754da6493d9c5d81265738
