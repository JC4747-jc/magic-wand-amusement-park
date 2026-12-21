# 打人柳 · 多树拒选与近树恢复

2026-12-21，源 e846f00734db867ab068527041368ff0ebf2a3ec。仅测试与报告。r1 测试代码遗漏控制器引用，r2 从接收器取回后运行成功。可用内存采样最低 3.589 GiB。

Unity 保存场景、研究版 OIV7 CPU YOLO、原发送器和 TCP，测试适配器注入标定、姿态和双目灰度图并手动调用接收器。先以模拟手势回放 163 次回包。抽打至 27.98° 时第 51 帧漏检，第三次重新观察时恢复跟踪，角度回零。下图只展示该阶段。

![失追与恢复、抽打、印记、宝箱](sequence.png)

随后连续发送六次，固定双目图各重复三次。[逐框记录](pairs.tsv) 含对同一输入重算的逐框深度门槛与接收器实际整帧状态。[服务回复](pairs.json) 去除了本机权重路径。原始回包摘要见 evidence.json。

- 165–167 帧使用 000008，两个不同 ID 的树框得分 0.7412 和 0.5935。左树只有 1/9 纹理匹配，中树初估 5.684 米但一致样本不足。两者均先因深度质量被拒，无法证明距离上限触发。每帧无跟踪对象，切换打人柳失败。
- 168–170 帧切回 000002，1.660 米主树通过定位，两个低分框被过滤。第 170 帧重新可选。跨图复用了时序 ID，不能据此推断物理身份连续。

未改生产门槛。生产树权重仍空。未验证双近树分别点选、真手势或 PICO。图片来自 [DeKUT DSAIL Miti360](https://huggingface.co/datasets/DeKUT-DSAIL/miti360) 地面阶段一，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，校正缩放后用于 Unity 预览，详见[来源](../public-tree-miti360-pilot-20261122/README.md)。

## SHA256

- Reports/tree-pair-20261221/live.py  f39e420c3a6fcce5dbd06ce37f8f0be4c377455e8bcc775dc516c8108c9cadab
- Reports/tree-pair-20261221/run.ps1  b87c59b8981120ba93ca5eb8d0711b32f6f78fdb61c3c409255fdcaba0076ce2
- Reports/tree-pair-20261221/TreeLive.cs.txt  74836358ef3ce622ff5441dee382f6b5c0991a880afa54da444ff835e309af6f
- Reports/tree-pair-20261221/willow.cs.txt  2767f5d46de6d9562d61965bc0ac69ad33561db31255e64a53a844b1b77e6b51
- Reports/tree-pair-20261221/verify.py  e438bb5d045c7b69e320a9caaea1d1d2071e82464a013d62ae10260ab0a31adf
- Reports/tree-pair-20261221/evidence.json  fa5dbc656e5a6b1917a63cca3eec4eca3cca99f5707f621f0e4494d67724db84
- Reports/tree-pair-20261221/result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/tree-pair-20261221/public-picf-chain.txt  973f25e0fe743c414aff3e9912e9c33c28dae863a55b11fcc1fb7252c379ee78
- Reports/tree-pair-20261221/loss.tsv  a92834d9b2ee360f16178f1150444a24fbe3155c807b465bd2a706cc6b3db7db
- Reports/tree-pair-20261221/willow-motion.txt  bd139911e5d20f3668ffc4f3545e811ec550d74b3cff6b6b1cfb086540e20a56
- Reports/tree-pair-20261221/focus.txt  49e7807c2c6353f39d08afa5dc2d7363324f5bca0140ab6e2f4e9973ea456aba
- Reports/tree-pair-20261221/gesture-timing.txt  736ce56a73f22dd553eec9297448f68d35dca74b8d3c4667467068cf092bf74f
- Reports/tree-pair-20261221/selection-checks.txt  d0cefd5cea059251e61b53a172decd116653ace6b4c7e4416b0dc70b11c7ecb0
- Reports/tree-pair-20261221/sequence.png  4f948017a3945dbf3fe9b5720e26df5ae8e3caddb88c4eca453a63290838a513
- Reports/tree-pair-20261221/pairs.tsv  fa81393bf72d659ba2badb50677af47f359151abf5ffc1a40e8ce7e2eff8e049
- Reports/tree-pair-20261221/pairs.json  0f3c2e37c39934a42db3affc6ce38e740562de7a3d3d253170bfa9e5c60476e0
