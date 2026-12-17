# 糖果雨网格修正与窗角联合回放

父提交 173c360af35880a4e43ec0ebc5374fd57569e9c3 的 Android 构建在 ParkRegressionChecks.cs 第 113 行报 Invalid feedback geometry: Candy。原网格 134 个顶点，超过反馈网格少于 100 个顶点的限制。现为 11 圈 × 8 边 + 2 个封口顶点，共 90 个。沿用原检查。

[透明背景预览](rain.apng) · [主场景截图](result.png) · [输入与输出摘要](evidence.json)

Unity BridgeStereoFusion → ParkRoom。公开双目 PICF 和模拟手势。保留捏合抖动、UI 和恢复断言，以 clip.patch 添加 25 个采样时刻位置检查。24 帧逐帧回读一致，固定视角菜单两旁透明，目检主场景帧，两侧糖纸、湖景和水母可见。1,860 项输入，147 个回放文件，复原 46 项。此处只记录 Editor 回放，不含 Android 或头显验收。

## SHA256

- Assets/Scripts/MagicMR/ParkFeedbackMeshes.cs  e46b63bb355644804b93401a45647cd69e289d5c5ee4a9f799197cb916de919f
- Reports/rain90-20261218/clip.patch  886cc7679b26d550a301ab56ccd2e37c9e91a819e1f53ffb6a95551fc8ce4e6a
- Reports/rain90-20261218/rain.apng  799862802f86148b145dbde0891aed7cd0647626c984bdea691053a77d02c1f9
- Reports/rain90-20261218/result.png  72ecfd955711dff3e775c9acbf95076183ecb983fc1123ad2fc3a3c05faa3204
- Reports/rain90-20261218/evidence.json  0e020e149e9c408a21d4b809531296619506341b20a2e6fdf2270bbd06f777dd
