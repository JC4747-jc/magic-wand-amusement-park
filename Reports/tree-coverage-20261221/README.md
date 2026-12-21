# 整树正例增量与小树回放

源 b75d3ff9171b15713e07fd4beec03e74bfaeaa59。2026-12-21 +08。仅开发实验，无权重或原图发布，生产配置未改。复用 [716](../six-ready-20261219/manifest.json) 训练 51 图，加 [detail r2](../tree-detail-20261219/r2/binding.json) 7 张与 [meadow](../tree-meadow-20261219/binding.json) 9 张已标正例。后者已进入 garden207 候选，不重复计为新采集。两批 8 张暂缓样本未用。未混入上轮 16 张负例。

## 覆盖与隔离

已看 manifest 顺序 0–66 号标框缩览，复看 5 和 42 原图。旧 40 框中 4 框面积低于 1%，13 框低于 10%。5 号是缆车旁雪坡小树，42 号隔窗，0、2、4、43 为盆景。两批新增 16 框中仅 1 框低于 1%，2 框低于 10%。54、59 主要为远树，53 有前景植被，65 雪景。未确认有足够草丛遮挡的近景幼树，框面积不能判定树龄和距离。

逐框反算误差小于 0.01 像素，检查 110 项保护元数据、历史作者和来源冲突。与 716 图及 18 诊断图比较字节、像素和近似图，另查批内 120 对。未命中不排除同一实物。只在独立目录放入 16 对文件，原验证 8 图不变。清单保留来源与许可记录，未独立核权或盲审。

## 训练和推理

67 张训练图中 13 张空标，56 个框。1 轮 17 批及 20 轮 340 批通过加载与权重变化检查。完整训练 56.75 秒，采样最低可用 RAM 5.077 GiB、GPU 4328 MiB。最佳开发 mAP50–95 0.78685，第 11 轮，旧版 0.79375。权重仅在 .codex-tmp/yolo-training/artifacts/tree-win-coverage-fit-20261221/best.pt，SHA256 5e4a4a68f284492396521d92a8fac0a93395d21071b342f005d7214588b83c10。

|开发检查|716|加负例|加正例|
|---|---:|---:|---:|
|跨场景出框图 / 88|11|2|17|
|树验证命中框 / 7|6|6|6|
|Miti360 640 命中 / 18|1|0|1|
|Miti360 960 命中 / 18|6|0|4|

沿用[同一评估](../tree-replay-20261221/README.md)，共 132 次新推理。DeKUT DSAIL Miti360，CC BY 4.0，[来源与处理](../public-tree-miti360-pilot-20261122/README.md)。置信度 ≥ 0.5、IoU ≥ 0.5，逐框一对一。960 相对旧版漏掉 pilot 3、7，无新增命中。跨场景 Tree 未完整标注，出框数不能当误报数。单次实验不能归因。未接入、未做新版双目或真机验收。下一步按近景幼树和草丛遮挡定向寻找独立来源，避免继续堆叠开阔地孤树。

## 复核入口

仓库根目录使用既有隔离环境。audit.py 复核及准备数据，兼容 PNG 和 JPG。Tools/tree_coverage_dataset.py 基于固定版训练脚本生成专用有界入口，修正根目录层级后运行。prepare.py 从前版回放派生专用入口。已有本机原始报告时只需运行本目录 verify.py 校验，不重复启动训练。

## SHA256

- Tools/tree_coverage_dataset.py  97b2ee0d66e28b4439db4f2f4a4f47bd8421e8408696112f80a10156af5a5152
- Reports/tree-coverage-20261221/audit.py  35996859412fe8bb7c7f462c3e9179bd870a932abf91c37e0fc491af56b1f55b
- Reports/tree-coverage-20261221/checks.json  ff3093d08f5487bee775f8de4c3999178b51707f60b252b84a677148fac52256
- Reports/tree-coverage-20261221/fit-resources.json  14b3cc0d5440c62beb737e968f6f3b3d7cd45998f64cddb9abf4940d6bdf11ed
- Reports/tree-coverage-20261221/fit.json  04c7ac7ec33f82bdfcf9da16858cffa8d072b3eec642d5416891c57679d647c3
- Reports/tree-coverage-20261221/manifest.json  0518d0003b5511af4d625fa6bb678ca3a623c2e777573d1a1a01d62dded840b1
- Reports/tree-coverage-20261221/plan.json  184c59647560603a76ead35b2e3ed34431508b8b0bae98e08e0b0de204fec782
- Reports/tree-coverage-20261221/prepare.py  c083b409958ad2a02341496c98cd5bf67d68f95cfc6d353c3bd9cda5cbaf70bd
- Reports/tree-coverage-20261221/report.json  40892bbbb44618a28edb15db237b3bf4ff90ccdcc6752a37c0bb86173e73b7fe
- Reports/tree-coverage-20261221/resources.json  ad381566031a7a4048d783ab9ba6c7087c9c0d72c7d795565bb17fcf860df940
- Reports/tree-coverage-20261221/smoke-resources.json  e56447cdca738da06a675e91428e2b9a748b05d8693885b41fe4e3b16e5610bd
- Reports/tree-coverage-20261221/smoke.json  58d7d149ad18baf5d0e2b809aaafc6c42ecff83cd3043bdf73888564f9dba45b
- Reports/tree-coverage-20261221/verify.py  4e35ba6580db96aa9521f5dddd1132245bdeab6c0dc676da788d43bebc3facd0
