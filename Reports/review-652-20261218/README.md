# 六组开发数据复核页 · 652

来源 mr/jc 28153d6376f1bc80c1c4cb013f490bbbd8455a1d。2026-12-18 +08。沿用[旧版 R1](../review-r1-20261218/README.md) 的 644 条记录，增加[室内盆栽](../plant-interior-20261218/README.md) 8 张。开发包 3b291be6fb6e5715ada012730489b624e9f19b65de6df24a61645a2c8dfcac31。保留原包与旧页，未上传原图、本地 HTML、截图或复核记录。

在当前机器的仓库根目录使用带 Pillow 的 Python 3.12。保留旧 644 页面、R1 包、652 包和本地照片路径。用 `python -B Tools/review_six_652.py --out pending-652.json` 构建或核验。输出报告须用新文件名。

打开 .codex-tmp/yolo-training/six-review-652.html，默认显示新增 8 张。前两张分别检查餐厅角落与门边遮挡。预测默认隐藏。可从 R1 页导出记录再在此导入，导出新文件 six-review-652.json。通过 `python -B Tools/review_six_652.py six-review-652.json --out checked-652.json` 校验。仅接受 652 与直接前版 R1。更早记录应先经 R1 页核对。不同决策或备注冲突会拒绝合并。

- 原包 1294 项保持一致，新包共 1310 项，核对 652 张图片与 769 个框。页面 SHA256 cfb3805fc5f6aa063282316fcfa01c4a5ce3963930be5892b8740a85ed46f694。空回执报告 .codex-tmp/pending652.json 为 ede89430c9a05a93b67a78e0514f0aae2782a75585376edef6f860e1a267722d。
- `python -B Tools/test_review_six_652.py` 在隔离 Edge 临时配置里通过 6 组 Python 回执用例、页面合并和拒绝、次图双框及 4 个筛选项检查。早期测试同配置下截图沿用合成值，已将合成用例单独隔离。实际查看 .codex-tmp/review652.png，1200×840，SHA256 32a0f13b80053823e4e1a020b26ef65aaabed1e420a4d874f1c90e70d5df3fb1，初始 0/652，餐厅两框可见。
- 未收到独立复核回执，页面记录不证明审核身份。当前 652 条待审，未训练、未更改生产模型。

## SHA256

- Tools/review_six_652.py  747f0a93d7ec5ad2d7e7c1f0d6390a5926aa4225ecaa2e9921cca1738a57e602
- Tools/test_review_six_652.py  95477360ce86eef842e3a426224dcc3edb99e317f3d619e5173a303c765e2c24
