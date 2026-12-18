# 非火机家具与盆栽独立复核候选

2026-12-18 09:37 +08，基于 mr/jc 10248c992fdb34828263de9acf08f119f27080b5。仅发布核验工具、来源与预标注记录，原图和 YOLO 文件留在本机 .codex-tmp/yolo-training/six-open-intake-20261218 的 room 与 plant 目录。未改开发集、冻结集、训练或动画。

[Open Images V5 框](https://storage.googleapis.com/openimages/v5/test-annotations-bbox.csv) 和[照片元数据](https://storage.googleapis.com/openimages/2018_04/test/test-images-with-rotation.csv) 的 SHA256 见 intake.json。照片按记录中的作者、页面和 CC BY 2.0 链接署名。原始框按类别序号、CSV 数据行号（首条为 1）、xmin、xmax、ymin、ymax 保存。转换为归一化 YOLO 中心与宽高。家具 19 张，0 Chair 79 框、1 Couch 9 框、2 Bed 16 框、3 Kitchen & dining room table 21 框。室内植物 6 张，来源序号 4 Houseplant 30 框单独转为 0，尚未确认符合 PottedPlant 口径。

以已有本地 CSV 和审核缓存运行 python -B Tools/open_six_intake.py --fetch，仅用于空目录。优先多框，剔除已知人员标签、群组、描绘、内部及过小框，筛除既有 Open Images 缓存 ID 和 869 条来源记录的已知别名。单路下载 25 张共 7036529 字节。运行 python -B Tools/check_open_six_intake.py 复查 CSV、哈希、尺寸、坐标回算和指纹。685 张开发审核图、90 张旧测试图及本批前序图的最小 dHash 距离 9，警戒值 ≤5。94 张历史留出仅比元数据与哈希。复跑 checks.json 一致。

未展示候选像素、未推理。来源筛查无法证明预训练独立或排除历史未记录曝光。多框筛选偏向密集场景。独立复核需查类别、漏框、遮挡、盆沿、重复、来源与既往接触。未批准盲测或训练。仍缺家具背景和蟑螂替补，原 63 张也待核实。

## SHA256

- Tools/audit_review_sources.py  4bbc480491d1289d68c40dc586851351c2793b0f7d9dc0caddb1c79d73691cbc
- Tools/open_six_intake.py  d226c50e709125a808c2827fe650dadd9660982edfd0a4a1f93a673fe6d826c4
- Tools/check_open_six_intake.py  0867b5d6a9854a1d1da1d472548097f53f73dd9c3a6ec5ab4a91431ea97375a4
- Reports/six-open-intake-20261218/intake.json  1a3b95a853d1982a4969bc72ff7bb3836a86404b22bdcf99531b32b47112bda8
- Reports/six-open-intake-20261218/checks.json  ded73bb51a66ec66293db2e75a847003a40c814bb4dd26ad5dd5af0ca9bb0721
