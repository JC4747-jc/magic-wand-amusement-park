# 家具验证与测试样本

2026-12-18 01:02 +08，基于 mr/jc 67a5621df0d292dbece9edd2a8cc58e57ff3be28 的[家具训练批次](../seven-room-20261218/README.md)。[索引](index.json)保留旧 649 对及另行隔离的 94 条。七套任务分开使用各自 data.yaml。

Wikimedia Commons 两批查询 432 条元数据，取得 41 + 29 张 JPEG，共 4,009,896 字节。已查看全部缩略图、入选原图和[回绘](../room-eval-20261218/review.jpg)。[清单](../../TrainingData/room-eval-20261218.json)记录 18 张入选及 52 张留审原因。留审照片不作负例。[增量包](../room-eval-20261218/room-eval.zip)内含逐图 ATTRIBUTION.txt，已核对来源页、下载地址、作者及许可。各回绘缩略图只缩放、加框、编号，分别沿用原许可。

新增 14 张验证图 37 框、4 张测试图 7 框。按可见轮廓标注，床含床头及铺盖，排除脚凳、床尾长凳和镜像。遮挡餐椅、条纹靠背及裁切边界需第二人复核。77347517 与 76375327 链接同一账号 Kgbo，已留出前者。18 个来源账号，6 张带坐标，与另外 5 个旧家具坐标及新增坐标粗略比对最近约 266 km。无法完全排除同地点、账号别名或其他预训练集交叉。公开卧室、展陈和酒店不代表 PICO 或用户住所。

| 家具 | 训练 | 验证 | 测试 |
|---|---:|---:|---:|
|图像|63|25|21|
|背景|3|2|1|
|椅子框|64|28|31|
|沙发框|24|9|7|
|床框|24|8|7|
|餐桌框|18|7|7|

七套共 667 对（505/78/84），768 框，117 背景。新增与已导出记录比对 ID、哈希、解码像素及来源组，包含新增水平镜像的最小 dHash 距离 12。逐框回算像素坐标，空标、错类、重复、越界共 72 次拒绝。未改训练集，未训练、未测模型性能。ADB 列表为空。

用含 Pillow 的 Python 在仓库根目录运行 Tools/extend_room_eval_20261218.py，需上一批完整包和本批增量。已回读本机 .codex-tmp/yolo-training/seven-room-eval-20261218.zip 共 1373 项，旧包 1335 个非索引文件逐字节相同。完整包仅本机保存，SHA256 为 4ddb85fe684d39b2e1b7e505601f489e22c10e396057daf02cba1d70304d9157。

## 文件 SHA256

- TrainingData/room-eval-20261218.json  aab6aa2fe0c87a7eeb4bba5707d569a801510a7c90c81908e40d4cad10dd103a
- Reports/room-eval-20261218/room-eval.zip  4418c241cd43a56163609c16e789bef21b7578391c842022c5d1f9babb2cde0b
- Reports/room-eval-20261218/review.jpg  089732305ebeabdb023bb73cc202c43e1b47f194dd61705802d16e287b450b30
- Tools/extend_room_eval_20261218.py  e5d0537b21e54719b7a4fb659d58f57bae0509dc258bc83905b24c84e12bd37c
- Reports/seven-room-eval-20261218/index.json  ffe942bc29db97dd89269b24ae50e3ee47866fd0d4a085f24b5a992ead2d872b
