# 浅色背景蜘蛛、多目标和衣鱼补充初标

2026-12-19 20:19 +08。基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 948cc5a15d7f47c9d09eb919273fc0f04d3ed467。据[三版同图复测](../six-win-val-sourcebugs-20261219-r1/README.md)选择补充场景。iNaturalist 公开观察，按单张照片核对 CC0。binding.json 保存来源页、作者、媒体地址、查询摘要、原图及补边帧 SHA256 和逐张处理说明。照片、查询缓存及回绘图留本机。

已逐张查看 17 帧，初标 6 帧，余下 11 帧暂缓。labels.zip 仅含 6 份 YOLO 标签，与 640×480 补边帧配套，不能直接套原图。未分集、未独立复核、未推理或加入训练。原 794 条记录不变。

|照片编号|初标|复核重点|
|---|---|---|
|712420334、649665568|各 1 个 Spider|白墙阴影、石纹与足尖|
|529964184|2 个 Spider|花上大、小个体相互遮挡|
|732160620|4 个 Spider|左后方失焦，上方两只小蛛需核对足尖|
|435923417、426865572|空标签|衣鱼，仅对 Cockroach、Spider 两类为负例|

已实际查看 4 张正例回绘和两张多目标原图。两只个体同时出现不等于两个框的 IoU 超过 0.5，尚不能证明去重规则对密集目标安全。未把数量不清的照片当负例。

## 检查及复现

- 先用开发及盲审元数据筛来源，不打开盲审图片。对 228 张虫类开发输入及新增批次检查原图和镜像感知哈希。候选帧再与 228 张虫类开发图及本批已选帧比对，最小距离须大于 7。未对盲审做像素比对。第二轮跨 acquisition.json 筛查发现两张旧图、一张同作者照片，均排除。其余暂缓原因见各行 note。
- 本机 .codex-tmp/yolo-training/insect-detail-20261219 约 12.35 MiB。初批复用 bug-confusers-20261218 缓存。双蛛查询使用 iNaturalist v1 observations，quality_grade=research、photo_license=cc0、taxon_id=47118、search_on=description，分别为 mating 24 条及 two spiders 8 条。按名称查询返回过少，后者 24 条请求超时后缩小页长。缓存固定后直接使用现有 intake.json、pairs.json、two.json，避免重新下载。在线搜索结果随时间改变。
- 在原工作区执行 python Tools/review_insect_detail.py 从本地输入重建并核对。python Tools/check_insect_detail.py 校验类别、成员、标签哈希及坐标反算。追加 --local 校验原图和帧摘要。两种检查均通过。下一步可将这 6 帧用于单独标记的开发诊断，禁止混入独立测试。

## SHA256

- Tools/bug_source_intake.py  7a48f506ed3e98520c65c5591b828a26193d7d081fd344610f2e16020f2004fe
- Tools/prepare_insect_detail.py  14ba0351703abeee413756d62950dc113b9ae37daa1da6e48357eec377196154
- Tools/review_insect_detail.py  0a835ec56e5df380183d8048e3f83c31c9b30d4425084f1d248b60c63aaf047d
- Tools/check_insect_detail.py  8243ab1fb090b94043a038955accfaaf55853536f57f944d0bee0b0b43c6326f
- Reports/insect-detail-20261219/binding.json  2985cbd7f8c86441a50f090cada4057e6fca3a145fd256d891c7d19f67e67022
- Reports/insect-detail-20261219/labels.zip  a1af181156c961c0c0f413385d866a89743c628f4b2b7e7de6809066b65e000e
