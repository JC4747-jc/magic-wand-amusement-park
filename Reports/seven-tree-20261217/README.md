# 整树训练集增量

2026-12-17 23:56 +08，基于 mr/jc 2bdc6664aaeff5e1c6f0455bed4c98c096130424 的[盆栽增量](../seven-plant-20261217/README.md)。七套任务仍各用自己的 data.yaml。[索引](index.json)保留旧 601 对和原来隔离的 94 条信息。

Wikimedia Commons 的 8 个地区分类中查询 154 条元数据，取得 40 张 JPEG 共 3,425,397 字节。看过全部联系表和入选的 15 张原尺寸样本及[回绘](../tree-open-20261217/review.jpg)。按可分辨单株框住枝冠及可见主干至地面，分叉共冠一框，连续远林不拆，118155003 公路两侧分别标框。花期、雾、秋叶、雪、夜景、街道和风机同框均有覆盖。夜景不保证单次曝光。25 张待审原因见[清单](../../TrainingData/tree-open-20261217.json)，不当负例。15 个来源账号，7 张带坐标，彼此及与 tree-isolation 旧 8 点的近似最短距离约 58 km。缺坐标和作者别名仍限制独立性判断，新增样本只用于训练。[增量包](../tree-open-20261217/tree-open.zip)内 ATTRIBUTION.txt 按文件列作者、页面和许可。采用来源站点的缩放图，单独提供 YOLO 坐标，回绘图为框选预览，原作许可见同包。

| Tree | 训练 | 验证 | 测试 |
|---|---:|---:|---:|
|图像|33|7|8|
|框|32|5|6|
|背景|3|2|2|

七套合计 616 对（472/64/80），670 框，116 张背景。逐图核对文件和像素、来源组、类别和坐标，新增与所有已导出图的最近 dHash 距离为 10。每张分别删首字符、清空、改类别、附加错误框，60 次均拒绝。验证集与测试集未变。未训练、未作 PICO 检测验收，旧火机 v6 原图仍缺失。

在仓库根目录用带 Pillow 的 Python 运行 Tools/extend_tree_open_20261217.py，需本机上一批完整包及本次增量。回读 .codex-tmp/yolo-training/seven-tree-20261217.zip 共 1268 项，旧 1236 项除索引外全部字节保留。完整包仅本机保存，SHA256 为 5b6ab03cb09b28d493c8f77579243f99d11aaf14049e3cf6b476bd498740db46。

## 文件 SHA256

- TrainingData/tree-open-20261217.json  9801a5eee7888c1a9c64253a05b06a23d13f9396111ec02f9c0c59d4a433ebe2
- Reports/tree-open-20261217/tree-open.zip  86ed818a1a19154dcdbedea6e3877d15698b285b3204e8db76ad8995298b5fdf
- Reports/tree-open-20261217/review.jpg  b93f4c85a431faca9db5b6f472d250fc6f436ce043a0b736cdb44e21a686a00d
- Tools/extend_tree_open_20261217.py  27bf0bdeb723b32c0ac22714d42751029319f385456d5a910eb4e8828abad302
- Reports/seven-tree-20261217/index.json  f088434cc22a7c14c91251a07971170959da9d28d8fbaf20bf30fbef284a7478
