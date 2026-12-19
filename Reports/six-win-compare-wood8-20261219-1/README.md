# 茶几误报与三批家具开发图对照

2026-12-19 19:09 +08。工作基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 96fa3c579d204f4e154163339269d5542bd19d5c。8 项检测与评分输入逐项核对父提交 Git blob。标签包和授权记录见 [六批归档](../wood-20261219/README.md)。

compare_six_bounded.ps1 -Wood8 使用新 RunId，在 Windows CUDA 上经 SceneRouter 单并发推理 32 帧。640 像素，置信度 0.399，NMS IoU 0.7，room 上限 8，同类 IoU ≥ 0.5 一对一匹配。退出 0，最低可用内存采样 6.182 GiB，进程树最高采样 799.57 MiB。check_room33.py 复算逐帧、逐类统计，核对模型和输入哈希，按图像摘要并入之前 [8 图](../six-win-compare-detail18-20261219-2/README.md) 和 [17 图](../six-win-compare-seats17-20261219-1/README.md)，共 33 张不同图片。未重复运行旧图。未使用盲审图或 960 变体。

|配置|新增 8 图命中/误报/漏检|其中纯茶几误报框|33 图命中/误报/漏检|排除纯茶几与密集候客区后的 31 图|
|---|---|---|---|---|
|原配置|9/0/2|0|37/5/25|35/4/15|
|716|4/7/7|3|31/19/31|29/15/21|
|indoor|8/8/3|2|33/21/29|31/16/19|
|dining|5/7/6|1|33/18/29|31/16/19|

已看本机 artifacts/six-win-compare-wood8-20261219-1/review.png 的 21 组错误叠图。茶几 oi-d7d3cd41bacca7b5 为空标签，所有检出均为误报，最近真值为 null。三候选均误判餐桌。木框沙发 commons-18542990 仅 indoor 命中。总计 21 件沙发中 indoor 命中 17、误报 7，原配置命中 13、误报 0。保留原配置，未替换模型。

本组含椅 38、沙发 21、床 3，无餐桌正例，不能估计餐桌召回。另见 [25 张既有开发验证](../dining-fit-20261219/README.md) 的餐桌正例，indoor 与 dining 各命中 6/7，comparison.json SHA256 8649891190fcca335de13cd18826fe3bce0a2367286066f272d09aced7ba6354。两组分开解释。补充图已经用于开发诊断，不纳入独立测试。尚未独立复核、真机验证或部署。历史运行器核验须使用对应提交。

## SHA256

- Tools/detail_probe.py  66683ebe733f5518d88a94ddb55e5e630d62d6ae750555de547a448295c9d133
- Tools/compare_six_bounded.ps1  ced82a27915e07632231077a9c1ffa63cc5b3cc1f97cc1b2f8540b1cabb82c05
- Tools/check_seats17.py  44d7a576f9c04067bf9c1fee786396d6ff25b00cba1188d8011fc5056167e98c
- Tools/check_room33.py  0e78f06f7f396cb329686cbb436dc5fe0b6b72f26bc9415d51b33583f02d502f
- Reports/six-win-compare-wood8-20261219-1/comparison.json  2bfeba9a35bb7204023125e7088a6d19e3f776b2dc668dccaf4deeca64b55a47
- Reports/six-win-compare-wood8-20261219-1/resources.json  34ff5500aa3c855483ddfb8573b223a08c3a53682ca1e04a6f88e1a532a83a95
- Reports/six-win-compare-wood8-20261219-1/preflight.json  d55d231a780df591d257334811ee967749d8a690f936121d4f1f6930d78c7d41
- Reports/six-win-compare-wood8-20261219-1/audit.json  e5bd4fd9df60f3bc11069b2dc2407d2fdced07186d2bc9acd8ea140c0c170cc2
- Reports/six-win-compare-wood8-20261219-1/pooled.json  6c43ea62471a4496c0927a60d40f0c0fea2f013492fd7eb7a52201832b5d8d01
