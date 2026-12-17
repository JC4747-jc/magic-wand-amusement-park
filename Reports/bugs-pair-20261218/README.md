# 双蜘蛛样本的来源核查与复核页

2026-12-18 06:39 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，mr/jc 来源 28c55aca2d46d16a3c040b32c13dae60a4a24e03。沿用 [两框提案](../bugs-scope-20261218/README.md)。原 652 包不变，另加 1 张未分集候选，仅供复核。

1. python -B Tools/check_spider_pair.py 核实候选仅在旧 independent-input.json 的 checked_previous_images 出现，未列入 18 张和 21 张评估记录。缺少本地同名文件时可读取仓库内 Reports/bugs-win-field-finetune-20261123/picf-independent-input.json，已核对同一 SHA256。排除提案自身后，在 156 份 TrainingData JSON、当前活动索引和所查评估记录中，未找到相同作者名、观察者分组、照片号、观察号或候选哈希。无法排除缺失信息或作者别名。
2. 对原图、640×480 画幅及镜像使用既有锁定脚本的感知哈希。训练 556 张、验证 96 张、冻结 90 张、历史 342 条路径的最小汉明距离分别为 18、20、18、16，均大于报警阈值 7。不同组可能复用照片，不能相加作为独立样本量。仅对冻结图计算指纹，没有展示、调参或推理。两次运行报告相同。
3. python -B Tools/review_six_653.py --out 新文件.json 生成或核验本机 .codex-tmp/yolo-training/six-review-653.html，SHA256 78502234d895a588b71964d3565f15878ccb5e47960e8fa2ec0efe21fea0f904。可在命令末尾附加 652 或 653 版回执。原 652 行逐项相同，合计 653 条、771 框。无回执时 653 条均待审。
4. python -B Tools/test_review_six_653.py 的隔离 Edge 测试通过，含初始双框、筛选、跨版合并、拒绝旧版写新图、标签变动、冲突和未知版本。已看本机 .codex-tmp/review653.png，SHA256 5b22c2908a59f1a299cb1b6ffc72ee3611fad755c3b91eaa02045d260ce8b8a1。测试使用临时合成记录，未收到独立二审回执。

本地照片和复核页未上传。未训练或替换模型，未进行真机验证。

## SHA256

- Tools/check_spider_pair.py  e327fadb96d1e932b494485eea99a332485076e25d70bffde4d8e0222009d666
- Tools/review_six_653.py  f034bc6c2e4cf5b78f66a9991e589ccd1c324a356b4b6c0f682b6db9a31aa1f3
- Tools/test_review_six_653.py  1692fcf9c65c9dcfc2d7befa528ea509ee17abb2331a6da7d4d8b727884bf34e
- Reports/bugs-pair-20261218/comparison.json  fcc44f00beac3442a289537f00ec72183a25f73efafde82ea7bcefef8bd481f9
