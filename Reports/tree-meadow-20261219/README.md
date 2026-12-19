# 整树补充标注

2026-12-19 21:28 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，发布父提交 1077313080fe02566215660f938cd62ede516cff。ADB 未列出头显，未新增现场会话。本批为 Wikimedia Commons 开发候选，未分集、训练、独立复核或设备验收。

从本机 tree-open-20261217 的分类与元数据中选择 12 个来源，逐个下载缩略图共 976145 字节，单图上限 800000 字节，照片仅留本地。最初 52366499 和 53741821 超时，仅这两图将连接及读取超时放宽到 15 和 20 秒后成功。来源页面、署名、许可链接、原始尺寸及摘要见 [binding.json](binding.json)，未独立核权。

已看 12 张原图及 9 张叠框。按主树可见枝梢至落地处标注，不含投影和连续林带。48566841 远树为 37×35 像素，28146590 沙地多干共冠暂按一株，53887225 保留可见根部，48782833 雪景枝尖需复核。107561365、58891982、52366499 由于交叠或截边暂缓，不发空标签。[labels.zip](labels.zip) 含九张图九个 Tree 框，类号 0，YOLO 归一化 xywh。逐个回读并反算至源图坐标通过。

来源筛选包含 110 张盲审元数据，未打开盲审图像。12 张图与原 828 条开发记录比较 9936 对，批内 66 对，未触发相同字节、像素或镜像近似规则。不同作者拍摄同一棵树仍可能漏检。旧整树训练及验证未改动。

具备缓存及六套本地数据时，在仓库根目录运行 python -B Tools/tree_meadow.py 核对采集回执，再运行 python -B Tools/label_tree_meadow.py 复建检查。回绘保存在 .codex-tmp/yolo-training/tree-meadow-20261219/check-编号.png。

## SHA256

- Tools/tree_meadow.py  8b11ff02cb5cca3f5864425ab6339e7c9cc053755bb7f2164bce3b33dfb4275a
- Tools/label_tree_meadow.py  dee7eaae9f0740a5866b4f075b5c13d68201d0f96f14e9fba70104d1d4014688
- Reports/tree-meadow-20261219/binding.json  971a11394c06df54c568432857ed93052e13fe1efefa7e0c098a1f7d1bc93200
- Reports/tree-meadow-20261219/labels.zip  fa031a897734fcc05055d4b07438c594af907030e5b9a1db56587981f2f397d6
