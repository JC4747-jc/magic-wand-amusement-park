# 餐桌、整树与盆栽候选标注

2026-12-19 14:29 +08。mr/jc 父提交 69885f6ce6d47777e88f7463a3c4cb8c41acad35，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。15 张不同来源的 Open Images validation 开发照片，已看全部原图和 7 张叠框。候选仅供复核，未加入 701 页、训练包或独立评估。

- 伸缩桌与圆桌图共 3 张桌子、12 把椅子。伸缩桌图左上角重复展示不计，商品图不能证明实景效果。圆桌图原有的两组椅子拆成八把，远侧红蓝两把只有椅背，活动桌是否属于餐桌待判定。
- 隔窗树、黄昏剪影和夜间庭院各一个主树框。需确认远景林带和被挡树干的范围。夜间宴会只标树，不作家具样本。
- 两张带盆的树形植物改作盆栽，包含可见盆体。其余 8 张无标签，不能当负例。

初筛误排带通用 Table 标签的图，修正后放宽单目标限制，取最大目标作为筛选线索。三轮成功取回共 5140394 字节。仅按元数据排除人员不可靠，原图和预览留在本机。与原 701 帧、92 张隔离图、上批沙发全部 10 帧及本批先前帧做含镜像感知哈希比较，最小距离 14。隔离图仅程序计算。工具只校验已知来源别名，不能证明作者绝对独立。

## 复算

依赖本机 .codex-tmp/yolo-training/dining-tree-20261219 下前轮 combined.json 及原始照片。screen.json SHA256 196b107924103ec0cf949eebf931449c9086d98c745ba790175cbbe879589f9d。用本机 Python 离线运行 Tools/collect_dining_tree.py 和 Tools/label_dining_tree.py。后者从 ZIP 反算每个框，验证类别、原图像素坐标、成员及哈希。预览为同目录 preview.jpg。不要覆盖已有采集清单。labels.zip 的 room、tree、plant 分别用各自类别序号。

## 来源

原照片的本地元数据许可均为 [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)。依据 Open Images 源框筛选，重新标注，照片不随报告分发。

- [Jackie ModernMiami](https://www.flickr.com/photos/117019363@N07/12984488575) · 8b1cc95385a22519
- [Alejandro Manuel López Garrido](https://www.flickr.com/photos/23050949@N06/5482090168) · 927e3a1efe86960a
- [Jose](https://www.flickr.com/photos/joeguitar/3461272655) · 7c65780f8eb6b964
- [OC Always](https://www.flickr.com/photos/ocalways/20871640300) · e538d42a14bc07ca
- [Jennifer Boyer](https://www.flickr.com/photos/jenniferboyer/1875263361) · 460de6f26a1e6f60
- [JJ Losier](https://www.flickr.com/photos/matsurika27/5910380513/) · 87c8b0dd49051559
- [Galeria del Ministerio de Defensa del Perú](https://www.flickr.com/photos/92793865@N07/15350291038) · 207206c41c624c21

## SHA256

- Tools/collect_dining_tree.py  facdbaa04f8f75a338be6e7dab60a6a7e11ba1bb2629e60697443c36e0251f07
- Tools/label_dining_tree.py  32ed8433bcb245ec2f4a951516f8f42acacd8f5fa1fba8186bc5e904f098781a
- Reports/dining-tree-20261219/binding.json  0f84191f2e6a458249b0bd5c405e9cb29f2a386f3f7077023915ad6f187286bf
- Reports/dining-tree-20261219/checks.json  9cd2dae257333c6f967bf0d748d1ec3506d32894c6774fea07d040462e4145e8
- Reports/dining-tree-20261219/labels.zip  15562074858b12fe7627b192244c98ae68dd1a5c77752cef9687d4a40e7e58d4
