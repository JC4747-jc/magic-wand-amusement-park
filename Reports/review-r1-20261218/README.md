# 六套数据 R1 标注复核

来源 mr/jc b1151fd6e918c30238046584f5dd1019ff7e90c6，2026-12-18 +08。[R1 开发包](../six-644-r1-20261218/README.md) 已更新右岸柳树，原 644 页仍用旧单框。新版在本机生成独立页面 .codex-tmp/yolo-training/six-review-644-r1.html，SHA256 3a1126ee2e788f13866dc4d1e32b8353baf2036299d64bcf92e408b233e23214。原页、标注和模型不变。

在仓库根目录用 Python 3.12，保留原 644 页、本地图片和 R1 包。运行 `python -B Tools/review_six_r1.py --out pending.json` 生成页面和待办。打开页面，按场景切换，选复核结果并导出。用 `python -B Tools/review_six_r1.py six-review-r1.json --out checked.json` 核对。输出需使用新文件名。只接受 R1 和直接前版 644 中未换标的记录，旧版含右岸柳树则整份拒绝。导出记录无法证明审核人独立。

- 644 张原图与 R1 包逐项核对，按包内类别表重建 759 框。首屏显示修订图及 8 张短边折算到长边 640 后不足 24 像素的照片。阈值仅用于排序。预测默认关闭，打开后为原有开发预测，右岸柳树计一次漏检。
- [逐图记录](spot.json) 依据 8 张原图与柳树页面截图，像素坐标取整。优先确认堤岸远树和蟑螂触角边界。未写回标签，未收到独立回执，644 条待审。未包含冻结测试集和打火机。
- `python -B Tools/test_review_six_r1.py` 通过 Edge 本地页面和 6 组回执测试。另看过 1152×780 截图 .codex-tmp/queue-r1.png，SHA256 09fa0ed7871f9c0b941e23f819d065316b7aca6d85513d12987359715eefdbb1。未上传原图、页面或用户记录。

## SHA256

- Tools/review_six_r1.py  ff15591ce50302a3eaa8ab4ee44740e145a6f21eb5127ec56778f923c6c4cc7a
- Tools/test_review_six_r1.py  340f95d06afdd365176b9140fc60dfae6b69c9d2e590b37275197b018c490dcd
- Reports/review-r1-20261218/spot.json  2b7ff7c752f4ea7ba86d50b37fc27f36f47987722f8e9ec88a2c702aa1b9e495
