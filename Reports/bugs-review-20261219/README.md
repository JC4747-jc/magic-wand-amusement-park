# 四批虫类开发标注复核

2026-12-19 21:03 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 8ee51b6cde8c61ed1de91cc534b2f500a7a3406b。

## 数量和隔离

汇总 insect-detail、bugs-multiple、bugs-interior、bugs-roach-groups 四批 20261219 的冻结 binding.json 和 labels.zip，逐图和标签摘要保存在 queue.json。50 帧共 45 个观察者组，其中 24 组 27 帧初标，含 6 帧多目标、19 帧单目标、2 帧衣鱼负例。33 个框含 18 蟑螂和 15 蜘蛛。23 帧暂缓，不写空标。

按来源、署名别名、图片及补边帧摘要核对 794 条开发记录和 110 条盲审元数据，未命中相同身份，未读取盲审图像。近似度仅比较四批内部及已核实的 228 张开发虫类图。距离 6 的 650550391 与开发图 454174452 已看图，分别为木缝蜘蛛和浅色表面衣鱼，仍保留警告。另对 tiny-invertebrates-20261219/acquisition.json 核出 745868101、743351950 两张原图重复，427912396 与旧图同作者。三者仅允许暂缓。初标与暂缓照片同组时，后续须整体处理，禁止跨分集。

## 复核方法

本机打开 .codex-tmp/yolo-training/bugs-review-20261219/review.html。先看多目标帧。可隐藏框或打开原图，按画幅可见范围选择类别和重画。选定结论后点击“导出复核记录”，下次使用“继续上次复核”读回 JSON。未保存草稿不会导出。重复照片、历史同作者、画幅裁切和相似度警告均可追溯。

使用现有训练虚拟环境从仓库根目录运行以下命令。生成页面需要四批本地素材和历史数据，照片、测试下载和审阅记录均不发布。

```powershell
python -B Tools/bug_review.py
python -B Tools/bug_review.py "$HOME/Downloads/bug-development-review.json"
python -B Tools/bug_review.py "$HOME/Downloads/bug-development-review.json" --pack
```

最后一条只为明确记录的帧写开发 ZIP，暂缓项仅留清单。保留原标签和来源组，文件名包含内容摘要，不修改训练集。页面显示初标，不计作独立盲审。无训练、上线或头显验收。

## 验证

Edge 执行 node Tools/test_bug_review.cjs，验证 100 次图片解码及尺寸、33 个框坐标、六档筛选、删框重画、三种模拟结论的导出回读、越界拒绝和 390 像素宽度。已查看双蛛截图。python -B Tools/test_bug_review.py 在内存重建 27 份标签，逐一哈希一致，含两份空标签，23 项暂缓均无标签，另核查 1 次修改、6 种非法输入。测试不产生真实回执。

本机页面 SHA256 94a32a77d9de70250748b45ca7484c55dc5510b5f91ba500a8634e28605c7cba，preview.png 4cc9162a6108c82689c673bdd437bd9cb1f206481b78326d5b735c89d172464e。

## SHA256

- Tools/bug_review.py  ef761489ecaafaa5f85acc9970f7741f22a85ca65baac889ec12ecbd4401b292
- Tools/bug_review.html  611181ca59003c81b985164fb4410691869d91e0fed121c36095a52f22c79372
- Tools/test_bug_review.py  a10009f55d654bed0cc48cd79d88ad668aa4ff33e9abf443417ad535c9f2c753
- Tools/test_bug_review.cjs  76153fef0a4f42516dc6079fa4660c6960663b139160f1bb2a7f7016f31d853e
- Reports/bugs-review-20261219/queue.json  bbe5050da582558e723fe48d6e3d499bcb2cf13358b216859a4d795b1b291802
