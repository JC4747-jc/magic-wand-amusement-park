# 石像卷轴出处行字号：试改后撤回

基线 `mr/jc@8bdae0d94c027b9bc783be67abde3bc825c28800`。问题：卷轴底部出处行（"The Met: 32.11.1 / 1972.118.82 | Our statue is fictional."）看起来约为正文的 70%。

## 试改

`ParkActor.StatueNarrative.cs.txt` SHA256 `91d1228582e90cfa68c15cec467bbf9755558904b99859da86a8db9de3495269`，只把 `NarrativeLabel("Source", -.225f, .031f)` 改成 `.045f`。基线文件 `0efe46d8fcab678e4742c5dfb69be260b496ac57227ad05ae2d04a3b7b1d6360`。

`run.ps1 -Tag v1 -Run`（2026-12-23）在隔离工程 `D:/MagicMRSourceCandidate/20261120` 暂放 1862 个输入，跑 `ParkBridgeRouteChecks.Run`，退出码 0，之后隔离工程还原为 1840 个文件。结果在 `v1/`：六个 Park 场景都从原 Bridge 菜单进入并返回，A/B/C/D 各 4 次施法被接受（`casts.tsv`），石像卷轴第 1–4 页截图 `Scroll-1..4.png`。

## 结论：不改

`v1/Scroll-1..4.png` 与 `Reports/statue-context-20261222/Scroll-1..4.png` 逐字节相同。原因在 `FitNarrativeLabel`：出处按 34 字符折成两行，原字号下宽度已顶到 0.9 的上限，加大字号后又被等比缩回同一尺寸。要再放大只能改成更短的折行，出处就会超过 2 行，违反 BridgeRoutes 的"出处至多 2 行"断言。因此这次改动是空操作，不合入代码；`mr/jc` 源码保持 `0efe46d8…`。

这只是编辑器虚拟预览，不是 PICO 头显上的可读性验收。真机上若仍嫌小，应整体放大卷轴（`narrativeScale`），而不是单改出处字号。
