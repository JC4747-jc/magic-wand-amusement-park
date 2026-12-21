# 主场景打人柳奖励时序

源 773183214c2931ea07680f26951589ff05895e8c。BridgeStereoFusion、研究树权重与 TCP 服务使用录制双目输入，头姿和手势合成。生产树权重仍为空。沿用[选树检查](../willow-support-20261221/README.md)，核对 [开箱动作](../willow-reveal-20261221/README.md) 在主场景中的实际进度。

以 D 被接受为零点，88 个连续 Unity 帧共一个事件。首见宝箱 0.333 秒，含约 0.3 秒施法飞行。后排 0.653 秒、前排 0.694 秒开始升起，0.972 秒到位。按上一帧激活和 unscaledDeltaTime 重算后续各帧，盖角误差小于 0.001 度，两排各取一枚的高度误差均低于 0.001 毫米。timing.csv 各列依次为帧号、相对秒数、帧步长、宝箱激活、盖角、前后代表金币局部高度、动作计数和追踪状态。Unity 采样不能证明头显刷新表现。

r1 在第 48 帧回复恢复后第 49 帧回复失追，原因未定。r2 将测试中同一轮的三个阻塞请求分帧，生产判定不变。141 条连续回复含两次预设空帧，三次观测恢复、重新选择和开箱通过，1840 项工程文件恢复。日志见本地 Reports/public-tree-miti360-hci-20261122/willow-clock-20261221-willow-r2 和本报告同名运行目录。新开箱未入 Android，真实手势和 PICO 待验。

已查看八格图，远景细枝偏暗，近景可辨七枚金币。双目图源 [DeKUT DSAIL Miti360](https://huggingface.co/datasets/DeKUT-DSAIL/miti360)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，校正缩放并叠加 Unity 预览。

![回放](sequence.png)

## SHA256

- Reports/willow-clock-20261221/live.py  92cf17c10056e04158f9fb8da90167b678ac5184dc0ed99cb2792f716e218888
- Reports/willow-clock-20261221/verify.py  8960fea4320cf46caa2677d5325e4a46302fa2068992761e3342f370d79e43aa
- Reports/willow-clock-20261221/run.ps1  ebc2e1d7a1198852577b6e837cb9405336d8844a6275e857df0c506aa3af0c4b
- Reports/willow-clock-20261221/TreeLive.cs.txt  0f2857313309c56c5cdca5ca7cd10e963e26bd815a18ca2f71fe9c813d3d0146
- Reports/willow-clock-20261221/willow.cs.txt  9a536c2a613ead0e5ad12ad1b4fa3769d50c13bf070064299ef1e9f9e2c60a65
- Reports/willow-clock-20261221/timing.csv  2fa371de6e02752579592f0fdb41c99faefcd16ca2dac2c0c2f88d912a569643
- Reports/willow-clock-20261221/evidence.json  6b1388638103aa1a39868a784e60f260fe20db0606a61bc227fadfe046b1d189
- Reports/willow-clock-20261221/sequence.png  d3539cb340a3979e9c654013f8244523bc8373a2ebdfac869bb2dc6af8b2eb25
- Reports/willow-clock-20261221/gesture-timing.txt  2bd745a803990741dfe38a9c905d97adcca525f381cb540a2dd7c42466dd6796
- Reports/willow-clock-20261221/result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/willow-clock-20261221/loss.tsv  253624c180ccc1431412b7e7f0aa09f10b7de4b519ccc5601bc7597631a195ed
- Reports/willow-clock-20261221/willow-motion.txt  8c6872e29becbddfa28c84b0d6817e933ea6b39d99fe4be24a489d0ca63fa0ca
- Reports/willow-clock-20261221/public-picf-chain.txt  a9ae7ffa3587a18cf90ab93031748c70e9dfeb12b24c3960d7e1177a1e924530
- Reports/willow-clock-20261221/pairs.json  c92ef5d3f76d787c8bc1088ffee4e3c9ccefda8d2f38f6d8dd27b190b64f8b7d
- Reports/willow-clock-20261221/pairs.tsv  2d6bd351a0966c5d45c16ccd9a15ab67222bd8ca7652907259a2989c123986b4
- Reports/willow-clock-20261221/reselection.tsv  867f156848bc21bb8bdf84d739a76ce51bfb0ae35e606d12fcfc48dcfef68646
- Reports/willow-clock-20261221/selection-checks.txt  d0cefd5cea059251e61b53a172decd116653ace6b4c7e4416b0dc70b11c7ecb0
- Reports/willow-clock-20261221/focus.txt  047bba8f3a64dcb31facd8f7fea15565328a4a47a1fcb781e5a4acfa2f0e289c
