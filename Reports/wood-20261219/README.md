# 木框沙发、床和茶几对照

2026-12-19 19:06 +08，工作区 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 32609b9dceecd7fa8448d90a8028a1dbcd2aafdc。接同源尺寸检查。开发候选，未分集、训练或部署。

## 采集和判断

已看 15 图共 3242202 字节及 8 图回绘。Commons 3 张，Open Images validation 12 张，作者、许可、原页、图片哈希见 binding.json。Open Images 来源集名仅用于追溯，不作为本项目独立验证。木框红沙发 18542990，茶几后转角沙发 e916dd0b766b2f40，三张沙发与一把单人椅 4b73b48c7858ae18，完整或局部床及扶手椅。合计 5 沙发、3 床、3 椅。低茶几 d7d3cd41bacca7b5 无四类目标，明确保留空标签。按摩台、吊篮、野餐桌、长凳等 7 图暂留，不作负样本。优先复核酒店房局部床、模糊椅边和后排浅色沙发。

来源名称规范化冲突时已排除一条。Commons 第四张 58119338 返回 429 后停止，待限流解除再请求。Open Images 两项连接失败后用 open_six_intake.download 的有界 curl 补齐。wood_collect.py --fetch 只下载缺少的 Open Images 照片，前三张使用既有本地 Commons 缓存。label_wood.py 核验开发池 731 条、先前补充 57 图及本批内部 11925 对指纹，无命中。未读取 110 张盲审像素，仅核登记来源和摘要。回绘 .codex-tmp/yolo-training/wood-20261219/review.jpg SHA256 f579d3c979828ac633e10576b7c434da4c0b5fb632aca99e9fd12fa6ae2f17f4。

## 六批合并

supplement43.py 从本地缓存和六批固定清单重建 supplement43.zip。含 42 张正例标签与 1 张茶几对照的空标签，以及 index.json。29 张暂留只列 ID。无图片、模型、盲审数据。逐条核对 43 张 JPEG 和标签摘要、坐标反算、来源去重与 ZIP 回读。38 椅、21 沙发、3 床、7 树、4 青铜兽，共 73 框。索引 SHA256 f6aff1526e11c6ad61daf3caeb72330965b373d912c7ebb5412a8bc35f5c0aa0。仅供开发复核，不得将已用于诊断的样本用作独立测试。

## SHA256

- Tools/wood_collect.py  b1a5ff8fd1b333d65386d559be7af69c355819edf40512d718e5651bf9ec1c39
- Tools/label_wood.py  4cf8ce8c184274426c877c97f881c9b878dcb62a72a1f214f1e0ff4b6ca0e981
- Tools/supplement43.py  c934552c0938054d7fcb02345c4329355f1da83ff26aadffcbc8f933303519b7
- Reports/wood-20261219/binding.json  fe409106ee1ec7656bcbed97d3a0f0ba46b6950cbe5cdf2e3fecf229638561eb
- Reports/wood-20261219/supplement43.zip  36f8c1e1b178448c0fea08b4025cd332d722ea4026e566f8dda82fc54703ffc7
- Reports/wood-20261219/labels/room/commons-18542990.txt  1ba0d520f6661ff3af405b84449e058ac39a3e5ad088e38f4a4f4129e5a32a56
- Reports/wood-20261219/labels/room/oi-1fd97b32298d03ae.txt  1884769bf234a3b6c30242752f8c3b0c095280bfb70d57c8df6eaa42473071fe
- Reports/wood-20261219/labels/room/oi-4b73b48c7858ae18.txt  a102968342ba1d2471ea1038233ec648ef568ba346bfbf63b3896f9438ece246
- Reports/wood-20261219/labels/room/oi-7c3b876233adde13.txt  b68e7dedb30948409536d8baacbd8422709744037ea4f8fa857dc9ee646b1239
- Reports/wood-20261219/labels/room/oi-d7d3cd41bacca7b5.txt  e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
- Reports/wood-20261219/labels/room/oi-e916dd0b766b2f40.txt  081f58dbb3d77ce98479e4e0da29da579f0d9e9245a065d1e1c344ae863725ea
- Reports/wood-20261219/labels/room/oi-ef87eba394783972.txt  06c01c5abbb63747eac8bca07e6e91146356aaf2ee7f79b30e795f5245649ff8
- Reports/wood-20261219/labels/room/oi-f6b18f69ec5b4f5c.txt  68a724cb7348380d6280d873f89df81d750092baeb511f3962e809d81421a7bb
