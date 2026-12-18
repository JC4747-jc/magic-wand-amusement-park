# 虫类小目标边界候选与双蜘蛛来源比对

2026-12-18 10:26 +08，来源 mr/jc 7da7974741bd5bb32911ce9acca331dc9b4acc20，本机基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。仅开发侧提案。原图、训练标签、冻结集、模型均未修改。

按 [虫类来源](../bugs-lineage-20261218/README.md) 核查十张短边小于 48 的训练目标，查看本地 .codex-tmp/yolo-training/bugs-review-scope.png 原图裁区与相机框对照（SHA256 89f5d4432369e9d99160645f5af8a12a9a77a15aee997f4332190deb0bc701c0），并查看三张 Edge 新框放大截图。身体及可见足部计入，触须和蛛网排除。坐标对应 640×480，文件按 Cockroach 0、Spider 1 编码，逐图署名、来源链接、许可和摘要见 binding.json。

|照片|旧框|候选框|依据|
|---|---|---|---|
|317256697|334 239 370 294|327 238 370 294|砖墙前左伸足端|
|720309638|265 202 332 246|260 202 332 248|左上与左下腿、下方足端|
|679293994|304 222 351 296|311 230 344 292|收窄空白，保留下伸长足|

其余七张本轮不改，117 仍待辨认投影。执行 python -B Tools/review_tiny_bounds.py 生成本机 .codex-tmp/yolo-training/six-review-tiny.html，--migrate 旧回执 新路径 可另存未变项。node Tools/test_tiny_bounds.cjs 在 Edge 与 Playwright 核对六次原框及新框显示坐标、原框禁录、各筛选数。python -B Tools/check_tiny_bounds.py 检查坐标回算、三种拒绝、模拟迁移 683 条和三条重审合并。没有真实独立回执。

python -B Tools/recheck_pair_sources.py 复用既有元数据核查及原图、相机帧与镜像感知哈希方法。双蜘蛛 747009561 对 554 训练、96 开发验证、35 暂存、92 盲审候选的最小距离分别为 18、20、20、18，均高于 7。未匹配到已登记的来源别名，不排除未记录的别名与场景重复。盲审图片只做哈希计算，未显示或推理。仍未给双蜘蛛分组。

## SHA256

- Tools/recheck_pair_sources.py  947aef413e77569b9057971f34f2ef1988c37ac8cfa00c9a43386efb3f688e90
- Tools/review_tiny_bounds.py  0f30e0d11279f470269d9f76a57dea094ce131d359ad26a5469461686cf8cab2
- Tools/test_tiny_bounds.cjs  c1859b2c89263757f3e71eb5a7d4eb5fe1144f3f09904db73f3ead48ee74f5c4
- Tools/check_tiny_bounds.py  cae9abfd0ed6e9910477e3f420cdbf25d62166159fba5dfe645bc7575eac7347
- Reports/small-bug-bounds-20261218/binding.json  38fe05248c93cdc1a03f7493381f51bf334d4f07c55c1690a77f1b31c3441736
- Reports/small-bug-bounds-20261218/checks.json  05fb7d7e2576221d3c0da6da5d6410758bb1fd072faebdc92b1fd7460ea75835
- Reports/small-bug-bounds-20261218/pair.json  901f0fcb74b492d36bb6548a405f0f519e769469ec1c8674c5503dd0d75633c3
- Reports/small-bug-bounds-20261218/inat-photo-317256697.candidate.txt  2e6965b615321c9de4355748256cac7781b64122a91968bc2c41f8d9636842dd
- Reports/small-bug-bounds-20261218/inat-photo-679293994.candidate.txt  0124969525abb9c58e9d1289e36ebe36f575e4ae52e6d02978c3d4216950956a
- Reports/small-bug-bounds-20261218/inat-photo-720309638.candidate.txt  0d8e51aeda013fab190dd081e2c78a57cdb40594c8c98697d320fa2150614752
