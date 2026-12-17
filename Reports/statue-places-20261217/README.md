# 第十四批 · 四处雕塑的开发评测标注

来源提交 578783b8f26b56ef596b9dd07fed394b833a4d74。仅数据，不训练、不替换权重。30 张 Commons 公开实拍逐张筛看，选 4 张，另 26 张 HOLD 不作为负例。[清单](../../TrainingData/statue-places-20261217.json) 记录文件页、作者、许可、坐标、类别来源与排除理由。[增量包](statue-places.zip) 内附 ATTRIBUTION.txt，照片沿用各自许可，[回绘图](review.jpg) 为缩小加框预览。材质按来源分类，未经现场鉴定，照片授权不代表雕塑版权已另行核清。

|划分|0 Statue|1 BronzeBeast|
|---|---|---|
|valid|巴西 Malwee 公园坐像 38053624|费城市场 Philbert 2168443|
|test|华沙持鸽少女 110937323|布罗姆亚德卧羊 61913820|

按可见雕塑外缘框选，保留手中雕刻的鸽子，排除独立台座、展示箱和岩石。检查四张原图和标签回绘。按 v4、外部基准、statue-outdoor 清单顺序对照 51 + 10 + 15 张旧图，未发现新增对象与旧图同像异角。旧图序号 5 与 9 外观相似，均属 train。视觉筛查无法证明跨站身份或铸件唯一性。旧图对照表本机 .codex-tmp/yolo-training/statue-places-20261217/old.jpg。

## 联合回读

在仓库根目录用空输出路径运行 `python Tools/prepare_field_labels_20261217.py --places --portable .codex-tmp/yolo-training/field-fourteen-20261217.zip --out .codex-tmp/yolo-training/field-fourteen-20261217`。索引见 [index.json](../field-fourteen-20261217/index.json)。450 候选中 327 HOLD，123 已标，保持 geo-6153245 隔离后 122 对（60/27/35），139 框，11 背景，121 来源组。雕塑累计 10/4/5。ZIP 263 文件，SHA256 6129cdafcb75b6fe0acd4c34432b9031412855586f69ee87e4742b4dd8c804de。旧 118 对与其余原有非索引文件逐字节一致，--desk 索引未变。

[历史比对](../field-fourteen-20261217/history.json) 覆盖 638 条、626 个不同文件哈希。对新增四图未检出相同文件、相同解码像素、dHash 距离 ≤5 或已知作者交叉。旧作者命中仍保留，历史火机训练来源不全。仅供开发评测，样本量有限，未验证 PICO 双目近距表现。

按清单、增量、回绘、工具、联合索引、历史报告顺序列出 SHA256

- d557c8f7355decf302ab465d9c8ceb960783c7f59dc8ac88488f6dff5d278ad5
- 903cc08128ea5858fb30069ba05cc7da9e0abda35fad6b1e04678bcc80dbaa0f
- 1cb6ce64054c16cd03f67071fc460a8906a43d38af773cbd66f7fc21c7c2f449
- c8b3a5a65fd1e44648cf36062a307b982de2720872e2178ad21efd22d181c75f
- 9e598a5899713eedd50282798039d0f0f60f331d0c0db432f5b722f6ed02ecfa
- f827030f46600a61601ec8913aa7245a47f5aff9ac249d2fe47d0432fedf30f8
