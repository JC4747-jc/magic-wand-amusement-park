# 六场景覆盖核对与沙发补标

2026-12-19 14:23 +08。mr/jc 父提交 ee605d13d2273e394ba504f856d296eec6c2e1d2，本地基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。核对旧复核页 701 行的 split 字段，478 训练、96 开发验证、86 候选、29 暂存、10 整图诊断、2 局部诊断。与实际训练包版本分开统计。来源字符串经别名归并后共 663 组，未发现训练与开发验证共享组。未证明拍摄地点和作者绝对独立。

|场景|训练 / 开发验证的目标来源组数|
|---|---|
|家具|椅子 22 / 10，沙发 21 / 9，床 22 / 8，餐桌 16 / 7|
|盆栽|19 / 10|
|虫类|蟑螂 62 / 8，蜘蛛 77 / 7|
|宠物|猫 54 / 11，狗 39 / 11|
|雕像|石像类 Statue 24 / 12，青铜兽 21 / 6|
|整树|31 / 6|

沙发训练侧 21 张 24 框，候选和暂存无新增沙发框。另取 Open Images validation 源照片用作开发候选，不能混入独立评估。筛除已知作者、图片和相似帧，比较 701 开发帧与 92 隔离帧的含镜像感知哈希。隔离帧仅程序计算。公开元数据的 Person 标签缺失不能证明画面无人，逐图查看后保留 4 张，6 张暂缓且不写空标签。首次采集 12 次尝试，成功下载内容 2584619 字节。原图及叠框图留在本机。

4 张原图共 5 沙发、1 单人椅、2 盆栽。逆光图将原单座沙发标注改为椅子，补两沙发和两盆栽，排除茶几与窗外绿化。两模型共享该图，必须同组分配。花布沙发图左侧置物台是否属餐桌、抱枕特写座宽仍待独立复核。未并入 701 页或训练包。仅发布标签与检查证据。

## 来源

依据本地 Open Images 元数据，以下原照片均标为 [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)，原图未改动。基于 Open Images 框重新标注，详见 binding.json。

- [Saké Puppets](https://www.flickr.com/photos/sakepuppets/5351019359) · 3b1d6bb240a0ae42
- [Amy West](https://www.flickr.com/photos/amy_elizabeth_west/4586518760/) · a04157ad11c879e2
- [Goksan Ozman](https://www.flickr.com/photos/goksanozman/9107913106) · f7e5307116d5c3a7
- [burritjoe](https://www.flickr.com/36013185@N08/14097323288/) · fce8194fab48c500

## 复算

依赖既有本机缓存及 701 页。在项目根目录使用本地 Python 依次运行 Tools/collect_room_couch.py（离线核对），Tools/label_room_couch.py 和 Tools/check_room_couch.py。原始采集使用 --fetch，已有目录不可覆盖。图片目录 .codex-tmp/yolo-training/room-couch-20261219，核对 boxes.jpg。独立解析 ZIP 五份标签回算原像素坐标、核验类别和来源。检查不代表人工批准。

## SHA256

- Tools/collect_room_couch.py  9371ef8e01339cc2c033f0de05e8b0c6ed857eb9d417a0cd2ff0dbeb8b87a57a
- Tools/label_room_couch.py  6bd0ea45c21e4158b5a6cd421834f7d8aff467e2ba2be35927cd377403edf05f
- Tools/check_room_couch.py  2fbf62b52254d81cb6a82cfb35cbbb26c9f3c123b20d08b96d5a2f5bf45b7cfa
- Reports/room-couch-20261219/coverage.json  49f6731bc55c843edd0311177e00ee3effaad8d1b9e40aa7099dfda55b4edd53
- Reports/room-couch-20261219/groups.json  23ebbc77e6eeb37265160e38b7589405d09cd89a5cbcd8d645caefa823baacd5
- Reports/room-couch-20261219/binding.json  759b5628fcb47947ec06639de7b48c503fe5a7e98bace3b397539ca7131559c0
- Reports/room-couch-20261219/labels.zip  5a8c1a1bafa49fb3a141067bb20ec0ac82a3ae71ad97bfd5a78b2cb4b4cf3946
- Reports/room-couch-20261219/checks.json  1d61e58592463c656b74fe4d2a1921e8c33a83ad9a05025740e76d80442e5c79
