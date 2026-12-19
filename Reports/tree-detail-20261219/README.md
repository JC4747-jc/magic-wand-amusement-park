# 整树增量候选

2026-12-19 18:32 +08。基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 mr/jc 6406d7b5579ef8c234e0fccf1dfe667ce121a78c。只保留 r2 作为本批候选。尚未分集、训练、独立复核或部署，旧 731 条记录未改动。

Tools/tree_detail.py --fetch 复用缓存分类与元数据，逐张间隔三秒，单张上限 800000 字节。启动前可用 RAM 约 7.6 GiB，C/D 盘约 135/345 GiB。十二张 Wikimedia Commons 缩略图共 1004428 字节，来源页、作者、许可字段与哈希见 r2/binding.json。照片仅留本机。已筛来源标识，未独立核权，不能保证不同作者未拍摄同一棵树。

Tools/label_tree_detail.py 校验标签、回绘并与 731 条开发记录逐对检查，训练 7620 对、验证 1152 对、批内 66 对未命中相同字节、像素或镜像近似规则。110 张盲审只比对元数据和摘要。

查看全部原图及两次回绘，7 图 7 框，包括冬季裸枝、逆光、开花树和 42×40 像素远树。主树从可见枝尖至树干落地处，远景不可分林带不单独标注。48391767 首版遗漏顶部细枝，r2 上缘从 y=32 改至 26。178297200 下枝和 52334821 左下枝与远景接近，需复核。另 5 张因截断或重叠暂缓，不作为背景。本机回绘 .codex-tmp/yolo-training/tree-detail-20261219/review-r2.jpg，摘要见清单。

## SHA256

- Tools/tree_detail.py  7c5b941dda960d245f9dbd009f245cce7c35995fbf67025fae0d9330dd0a3595
- Tools/label_tree_detail.py  1658f7d416d06aff521be5daabc82cf8f7d5fb279271650defaa31be06807873
- Reports/tree-detail-20261219/r2/binding.json  fc8d8024e741677a2417209966254e4b5ddfbe7f9624ffd68571508b04eb46cc
- Reports/tree-detail-20261219/r2/labels/tree/commons-183153948.txt  0d169a29e71826c38d211ebdb13c7f3dff526710d2ca72429a383912cba2a19b
- Reports/tree-detail-20261219/r2/labels/tree/commons-178297200.txt  cb5ce89f5c01c43ca8319971c7f4af251146726f2b279e9096d57835be4011c3
- Reports/tree-detail-20261219/r2/labels/tree/commons-93659342.txt  c561bc562347caa6fad78224c2a4cc58b01084b8385abb16a5478516cd4bba47
- Reports/tree-detail-20261219/r2/labels/tree/commons-80043303.txt  30cda0c5e11e5fe472d49eb66265325bcca4b86ce51c869792f4ecc3fbd150c1
- Reports/tree-detail-20261219/r2/labels/tree/commons-8822830.txt  6b9ef0355570e2e455cc0f9f9240739648426a20d8ac913fd9614c869ae1f1ed
- Reports/tree-detail-20261219/r2/labels/tree/commons-52334821.txt  0d3e874ae687bc509cde5eff19f8f319a3fb07abe925362e1e7ff62c123a2dad
- Reports/tree-detail-20261219/r2/labels/tree/commons-48391767.txt  5b628e89a6e12aeaf56914f77279b200af315e8e6d76d8c38413d7df3360c330
