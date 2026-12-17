# 便携火机单目标训练增量

2026-12-18 00:01 +08，基于 mr/jc f21ea5244bde277c7a9b655abf91dc01e7000487 的[整树批次](../seven-tree-20261217/README.md)。12 月 17 日开始采集，增量包按采集日命名。完整[索引](index.json)保留旧 616 条及另行隔离的 94 条，七套各用自己的 data.yaml。

Commons 查 159 条元数据，实取 44 张 JPEG 共 1,939,199 字节。已看 44 张缩略图、全部入选照片及[回绘](../lighter-scale-20261217/review.jpg)。17 个来源账号各选一张单目标照片，27 张因截断、遮挡、散件、工具形态或多视图等留审，不当负例。[清单](../../TrainingData/lighter-scale-20261217.json)记录逐图判定。[增量包](../lighter-scale-20261217/lighter-scale.zip)保留站点 JPEG、YOLO 类别 0 lighter 标签及 ATTRIBUTION.txt。核对来源页、图片地址、作者及许可。回绘仅缩放、加框和编号，各图分别沿用包内对应许可。

按可见外壳、点火部件和翻盖标注，排除火焰、握持手和反光。84865740 两台电脑之间的目标为 25×67 像素，34845487 屏幕前的目标为 33×100 像素。94081441、14826468、61877910 有手持遮挡。旧图 89840612 的 13 框占火机训练框比例从 13/26 降至 13/43。没有实测距离或头显采集信息。

| 火机 | 训练 | 验证 | 测试 |
|---|---:|---:|---:|
|图像|34|6|9|
|框|43|5|7|
|背景|3|1|2|

七套共 633 对（489/64/80），687 框，116 背景。新旧及新增之间比对 ID、文件、像素与已记录来源组，最小 dHash 距离 9。不同账号别名仍可能漏检。新增标签均独立还原至原像素坐标。空标签、错类、重复框、越界框共 68 次负向检查均被拒绝。未动验证或测试集，未训练。ADB 设备列表为空，缺旧火机 v6 原图与 PICO 采样。

在仓库根目录用带 Pillow 的 Python 执行 Tools/extend_lighter_scale_20261218.py，需本机上批完整包和本次增量。已回读本机 .codex-tmp/yolo-training/seven-lighter-20261218.zip 的 1303 项，原 1267 个非索引文件逐字节一致。完整包留在本机，SHA256 为 cb6bf4ca6062d7c763733c39f6e8fedc822dbf8ca637f275c7e21af8df2b9b76。

## 文件 SHA256

- TrainingData/lighter-scale-20261217.json  cfae659ad3528b4dc116a4867727d840b5dd84c4d287b183b469c75aeed30666
- Reports/lighter-scale-20261217/lighter-scale.zip  9cbb94e07972f0bb93eb2ec083fa9ae60e7f03d08e8c25baf79eb14a7fe1c255
- Reports/lighter-scale-20261217/review.jpg  e835193bed009fbf44568d3306ab750a42dc78c25a38e81c015b95197747cc9d
- Tools/extend_lighter_scale_20261218.py  6d8d38ab45c2fba1f01e55ea7db40957b611c66e2754ce7a1d50457b73083889
- Reports/seven-lighter-20261218/index.json  2027006aef27d75308f38ac83fd7c172c4cf696d9e2727613cf315fa2a8b5d92
