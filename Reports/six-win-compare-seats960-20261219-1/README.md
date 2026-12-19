# 同图提高推理尺寸

2026-12-19 18:59 +08。工作区 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 c583f2a90b3b9b0473a76c57bce8266af4cc4ceb。复用 [640 检查](../six-win-compare-seats17-20261219-1/README.md)。compare_six_bounded.ps1 -Seats17 -Seats960 配合新 RunId，check_seats960.py 复算 68 帧，并核对 8 项源码配置输入、环境版本、权重、训练报告、标签和照片哈希。实际调用 SceneRouter，settings.max_det 为初始值 1，room 路由按配置替换为 8。置信度 0.399、NMS IoU 0.7、同类匹配 IoU ≥0.5。未增加源图细节。

|权重|640 命中/误报/漏检|960 命中/误报/漏检|候客区 960 命中/误报/漏检|
|---|---|---|---|
|原配置|19/4/20|10/2/29|1/1/11|
|716|20/11/19|10/9/29|2/2/10|
|indoor|16/11/23|11/6/28|2/1/10|
|dining|20/7/19|13/9/26|3/2/9|

已查看本地 artifacts/six-win-compare-seats960-20261219-1/review.png 中 52 组误差。四套模型在 17 图均损失命中，候客区最多返回 5 个目标，低于路由上限。两张红沙发均未正确命中。保持原配置。样本来自补充开发池，非独立测试，未训练、部署或验证设备。历史运行器及核验脚本以各自提交为准。

## SHA256

- Tools/detail_probe.py  1edd6f43830a47dcbf42c98bf5eb4d551c6f5d838aa0f980207a415ae3d1992e
- Tools/compare_six_bounded.ps1  d75fa3cf007baa15680a82f6f99ec87c1104d7ea49cf52a9a0651b3840b923c5
- Tools/check_seats17.py  aeb4459466c6c5b76413cb9216f84d768c8fefed7f7223e020211be0521fca3f
- Tools/check_seats960.py  5e6399c422dd6dfc22e5dcbfe31634631fa6cade005c9c63295116f4c131f88f
- Reports/six-win-compare-seats960-20261219-1/comparison.json  023a3e55aa6442b0168a136c6a179c817683e4da4f49a2174bca4f0be3ce7403
- Reports/six-win-compare-seats960-20261219-1/resources.json  92ac5226c039f0f121dab77e2b47f0557264728504cee83867dc3faec20ce750
- Reports/six-win-compare-seats960-20261219-1/preflight.json  71de197b665960e77bb630fe7a09790d6abc581a8be449bffb134a7047e1280a
- Reports/six-win-compare-seats960-20261219-1/audit.json  f14eb0fc7d9a4ca7a1bcf463b50569204e75af2a44cc086c4045dae4a1dc2282
