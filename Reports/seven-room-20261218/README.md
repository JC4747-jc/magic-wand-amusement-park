# 家具训练集增量

2026-12-18 00:08 +08，基于 mr/jc 607d32c6bd4316208d901459eb0c9a106486556b 的[火机批次](../seven-lighter-20261218/README.md)。[索引](index.json)保留旧 633 条和隔离的 94 条信息。各目录各用自己的 data.yaml。

Commons 查询 320 条元数据。两轮分别下载 56 和 19 张，共 4,268,194 字节。已看全部缩略图、入选的 16 张原尺寸样本及[回绘](../room-home-20261218/review.jpg)。15 张正例及 1 张空房背景仅用于训练。59 张保留待审，[清单](../../TrainingData/room-home-20261218.json)记录取舍。[增量包](../room-home-20261218/room-home.zip)含 JPEG、标签和 ATTRIBUTION.txt。已核对作者、许可、来源页及下载地址。回绘中的每张照片只缩放、加框、编号，分别沿用包内对应许可。

绿色椅子 21 框，黄色沙发 11 框，蓝色餐桌 5 框。排除茶几、灯架和镜像。39382482 含桌布与五把餐椅，134298657 的两把后排餐椅只标可辨靠背，118542433 标两侧被截断的沙发。遮挡和边缘截断样本待第二人复核。来源包括酒店、陈列空间和户外宴席，不能证明出租屋或头显视角表现。16 个账号，仅 2 张带坐标，账号分组不能排除同地点或别名。

| 家具 | 训练 | 验证 | 测试 |
|---|---:|---:|---:|
|图像|63|11|17|
|背景|3|2|1|
|椅子框|64|6|28|
|沙发框|24|3|7|
|床框|24|3|3|
|餐桌框|18|3|7|

七套共 649 对（505/64/80），724 框，117 背景。新增样本与已导出样本比对 ID、哈希、解码像素、已记录来源组，最小 dHash 距离 14。已按实际类别表逐框还原像素坐标。每个正例测试空标、错类、重复和越界，背景测试误加框，共 61 次拒绝。验证和测试未变。未训练，ADB 列表为空，PICO 实拍仍缺失。

带 Pillow 的 Python 在仓库根目录执行 Tools/extend_room_home_20261218.py，需本机上一批完整包和当前增量。已回读本机 .codex-tmp/yolo-training/seven-room-20261218.zip 共 1336 项，旧包 1302 个非索引文件逐字节相同。完整包仅本机保存，SHA256 为 a226d84d37600992a675b20c618f7bc3559f9bbb9909221a5c910f903971bdf5。

## 文件 SHA256

- TrainingData/room-home-20261218.json  c58fb5ad72aa7218501dba680ae1acfdfa42ee5afe89eedb4b8c5a90fef0f2d0
- Reports/room-home-20261218/room-home.zip  049a73326ffb11217b807ec91c31e8838ef92f1935b423cfcbbccb3691832952
- Reports/room-home-20261218/review.jpg  82a8b568f0195fc94002591ee0c8f6129eb9d27c2278f0820858263231d8cdf7
- Tools/extend_room_home_20261218.py  dd4ea6d7b9beae7ec60934a61f3f94747ef61e2bb920c3bbc20fe16163453ffe
- Reports/seven-room-20261218/index.json  d3975e73fa4af17c5ed960a6efbacee6bdb89741bf21476f4126e9cf70e9caba
