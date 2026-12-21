# 草丛和林下幼树标注候选

2026-12-21 16:23 +08，源 80ca99c43890d6eef16c51d864ee59eda4ce2bd0。接续[正例覆盖](../tree-coverage-20261221/README.md)。新采 Wikimedia Commons 缩略图 16 张共 1,670,175 字节，宽 500。原图、元数据及叠框只存本机 .codex-tmp/yolo-training/tree-saplings-20261221。已逐张查看 16 张图和 4 张叠框。[绑定清单](binding.json) 记录页面、作者、许可字段、哈希和暂缓理由。未独立核权。

|标注来源|作者及许可记录|范围|
|---|---|---|
|[蕨丛](https://commons.wikimedia.org/wiki/File:Regeneration_-_geograph.org.uk_-_262184.jpg)|colin grice · CC BY-SA 2.0|可见幼树至草丛，右上树截边|
|[林下长叶松](https://commons.wikimedia.org/wiki/File:Pinus_palustris_15years.jpg)|Sue Waters on Flickr · CC BY-SA 2.0|下部松针与草重叠，底边需重点复核|
|[草地松树](https://commons.wikimedia.org/wiki/File:Pinus_kesiya_(Khasi_pine),_sapling_(SaatPilot).jpg)|Steffen Bauer (www.saatpilot.de) · CC BY 4.0|针叶至树干根部，不含右侧树干|
|[新栽树](https://commons.wikimedia.org/wiki/File:A_newly_planted_tree_with_a_watering_bag.jpg)|Gogerr · CC BY-SA 4.0|雪地裸枝，底部不含浇水袋主体|

[YOLO 标签](labels.zip) 包含 4 个文件，类号 0 对应 Tree，归一化 xywh，回读与框坐标验证通过。另 12 张暂缓，不生成空标签。110 项保护元数据筛查，未打开盲审图。与 939 条历史记录、18 张 Miti360 诊断图及批内进行 15,432 对检查，无相同字节、相同像素或镜像近似规则命中。作者和来源标识不等于独立拍摄会话。未分集、训练、部署或独立验收。

## 复核

本机仓库根目录使用已有隔离环境先运行 Tools/tree_saplings.py 只读核对，再用 Tools/label_tree_saplings.py 校验。元数据基于 Commons API 的 Saplings 分类、草地及松树关键词结果和页面标题查询，四份缓存已固定摘要。搜索繁忙时缩小查询到标题或分类。规范化标题撞名排除 34161409。首轮 12912399 收到 HTTP 429 即停止，未重试该文件，后续仅用其余独立来源的缩略图，单工间隔 3 秒、每张上限 800000 字节。下一步用固定权重比较四张图的前景定位，避免将看过预测的数据当作独立测试集。

## SHA256

- Tools/tree_saplings.py  2cb88e91f338ad14e56f309f74050829225d072d56786a0a26528b5152fb64eb
- Tools/label_tree_saplings.py  2751e7c21b6d84b0b42cc96ae4aec9a1e15162d58ddf5497b60f8155c61b99dd
- Reports/tree-saplings-20261221/binding.json  24fb1d1ecf74c1006842f32096bed22398261fbe5f9c761f7c7895522dc907e3
- Reports/tree-saplings-20261221/labels.zip  b00df67a69b6cb79529d9c4227ab39d1eca3f9d570db72dbb8fd81ff01a40f91
