# 雕像开发集复核与陶瓷双犬候选

2026-12-18 06:45 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，mr/jc 来源 5c67036d49255608a6c4838fe2ae662c178a84d7。原 652 包和双蜘蛛候选未修改。

运行 python -B Tools/audit_statue_scope.py。已看 .codex-tmp/statue-r1/ 下 0.jpg 至 5.jpg 的 126 张缩略叠框。106 张训练、20 张开发验证，69 个 Statue、68 个 BronzeBeast，23 张空标。另看 0、1、5、9、27、31、35、40、58、76、79、81、82、85、92、101、116、117 的单图。检查结果如下。

- 5 张框边距至多 2 像素。0 为截断半身，1 右侧图腾柱及 81 两匹马受画幅裁切，27 和 117 轮廓贴边。贴边不自动删图。13 张含长边统一到 640 后短边小于 48 像素的框。
- 30 张多主体。pack、pose、rider 的 27 张共 56 框逐图与来源图哈希、尺寸、类别及像素坐标相符。记录保留原始 HOLD_NOT_NEGATIVE 及后续开发候选状态，均未批准正式训练。5 的母子和 9 的浮雕沿用整件作品框，独立二审需核实是否应拆分。35 的双头兽是一体造型。
- 11 份馆藏空标核对了材质字段，含绿色釉陶犬 76。额外筛看 pack 未选的 5 张。130861735 和 41493832 的摄影者已见于来源表，168826234 材质不明，195220506 两犬严重重叠，均未新增。
- [双犬陶瓷藏品](https://commons.wikimedia.org/wiki/File:Figure,_two_dogs_(AM_1990.204-1).jpg)，Crown Lynn Potteries Ltd / Auckland Museum，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。缓存图 500×375，说明明确陶瓷，沿用 [材质规则](../statue-field-train-20261121/README.md) 单列空标提案。TrainingData JSON 和活动索引未匹配所查来源与哈希标识。与 652 开发图、90 冻结图的镜像感知哈希最小距离分别 18、20，均大于 7。未对冻结图做模型推理。别名或未登记来源仍可能遗漏。

运行 python -B Tools/review_six_654.py --out 新文件.json，可附加 652、653、654 版回执。本地 .codex-tmp/yolo-training/six-review-654.html SHA256 12863ccc9c5a881b06cc6d31d8ea6915a7b8a1b334e7e913821fb97137bf1733。653 条旧记录逐项未改。转换为同一整数像素坐标后复核全部雕像框，图像与标签仍严格比较 SHA256。共 654 条、771 框，两个增量均未分集。

python -B Tools/test_review_six_654.py 在隔离 Edge 通过 8 组回执检查与浏览器导入、筛选。首屏 .codex-tmp/review654.png 已看，SHA256 bee1631d29dc9b8b975ccca18b912ffb3ff312c90d5db568fd4d87c3e583fa02。合成记录仅用于测试，未收到独立二审回执。未上传照片或本地复核页，未训练或部署。

## SHA256

- Tools/audit_statue_scope.py  131019876c371c28548bb32cb529cd8cb0eec1dfb988a2c867f1836a8b9fc056
- Tools/review_six_654.py  ba1f62b681c55649267fae7bfba1c31173b5da2f5076acc9aa002e5d98d9bd47
- Tools/test_review_six_654.py  2c65e07cfd952aa6e0e6f8e5aa0be88bc1b0ec9ad9e397f56ca2d98b3e27464d
- Reports/statue-scope-20261218/audit.json  da54867a5169e0ed501270550a6d77f3a9b7563a3f1be358676b31ce46c999d4
