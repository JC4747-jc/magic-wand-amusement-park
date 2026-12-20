# 六场景捏合与画圈回归

2026-12-21，mr/jc 28070dce1be917f5f6c8e191e659078981796352。核对 1858 个 Git 文件、两个测试文件及 HCI eae26868f857a7607a9fa2973fe9bc88c0260740 参考哈希。桌面 Unity Editor 从 BridgeStereoFusion 菜单进入六个场景并返回。使用 Virtual test 和模拟手部采样，经 ProcessHandSample 识别。未测实时 YOLO、Android 或 PICO。

v1 树场景截图后采样最大间隔 424 ms，画圈漏触发。v2 截图后等待 0.85 秒才开始下一次动作，未改生产代码。正例播放时最大间隔 18.22 ms。每场景各执行一次快速捏合与一次画圈，12 次均仅触发一次，核对目标、Revision 及状态，植物 A 仅核对目标、Revision 和反馈记录。每场景每种手势在正例前连续测试 UI 中断、失跟、时间跳变、超距、慢动作，合计 60 次均无识别或施法。异常输入在单个更新内使用合成时间，各例之间重置跟踪。每组结束后恢复正常施法，未逐例验证恢复。

已看 12 图拼图。湖景、梦泡和植物表情可辨，出租屋 A 水彩较淡，树与石像末帧不足以判断运动幅度。截图保留调试菜单及透明背景，未做完整美术验收。

本地用 MAGICMR_TAG 区分运行编号，run.ps1 使用有界启动器。verify.py 2 核对 v2 记录、源码及 1840 个还原文件。最低采样空闲内存 4.39 GiB。原始日志位于 Reports/park-bridge-routes-20261122/bridge-taps-20261221-BridgeRoutes-v2。

## SHA256

- Reports/bridge-taps-20261221/routes.cs.txt  37ba8adafcef33f3c2abccb93d5c4b140a0a6314033292c27defe5da6237c372
- Reports/bridge-taps-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/bridge-taps-20261221/run.ps1  8a2a2c0fdcd00cf7ec7e55b7b6204daddffa6a3c5a10d2ecb4d880eb612ce3d5
- Reports/bridge-taps-20261221/verify.py  cb60982d01007fa956c84b8812e8048acc852d56d3e743d9105f6be547a3d795
- Reports/bridge-taps-20261221/evidence.json  ab5e6a32ee923d9911a9718bac6442e213c8657bbea075001770e789d3583c88
- Reports/bridge-taps-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/bridge-taps-20261221/effects.txt  e3ad06777ab429d6a188ca41e460c71449d751ddf262bff06e513943df00d6c5
- Reports/bridge-taps-20261221/routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/bridge-taps-20261221/casts.tsv  e22c9b5fa04aaa7fc4962cfeba076473c2cbb60fe8e595bcd8321de2e5d5f770
- Reports/bridge-taps-20261221/ParkTree-1.png  769cf1a2ff81a9dbbfc3d5f3109b8f4da83060cc4e30da941e9e014c63e04bd1
- Reports/bridge-taps-20261221/ParkTree-2.png  0e3ffeb9142ef43b491f4cb1ebb1f850c1302314c747575395e6a796c5b6d9d5
- Reports/bridge-taps-20261221/ParkBugs-1.png  f9676ac7d5e1f254be5663a5a3cc2eda6b4bc42b9385787312b893b02b348697
- Reports/bridge-taps-20261221/ParkBugs-2.png  bc209cb0172202cb7a6b449707feeca3c169c0f93fc7e88aa91416d8207c5df6
- Reports/bridge-taps-20261221/ParkStatue-1.png  cdbb6cf54824d65b995eb1a777067f4647bd13ad2af359b8eeed5ce516ac84e0
- Reports/bridge-taps-20261221/ParkStatue-2.png  02df4e3040809450f71310976b18af22c6add54920279e6c7572395899834640
- Reports/bridge-taps-20261221/ParkRoom-1.png  8ffb4311a09ff8df5a8fc9f8d58db9e972b60c739a5a4a1404f9f0b4081d86b6
- Reports/bridge-taps-20261221/ParkRoom-2.png  0b31fcea8ab72b05957a1170f7c6525a3bd570d2e2fee2c1786d0fdbff950d79
- Reports/bridge-taps-20261221/ParkPlant-1.png  570b0c6e7ea09bcf11d77af3578df2d84f34c19b5e3aeab0919a5285a8f2e0ab
- Reports/bridge-taps-20261221/ParkPlant-2.png  fde4519ee37feec824645b2b3d77dfcd255040d879ec63d7b59332b4ea64a96f
- Reports/bridge-taps-20261221/ParkPet-1.png  e342d195018862516c7bf92e0c72d5538e1268b47ff661f0f421298afbbc987b
- Reports/bridge-taps-20261221/ParkPet-2.png  a167d6752ac2104fe750d294e29f728575dc874dc29da1ed5b7a3c520d8cbfb4
