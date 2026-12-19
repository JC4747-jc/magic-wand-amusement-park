# 虫类同框样本核查与候选标注

2026-12-19 20:37 +08。基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 cbe3bcfcf74ef324b6a5d6061b9721f8ed7f37e8。

核对 source-boundary794-20261219/candidate.json（98c71b9af14ae587d2c768554fafa8fa045fac9aaf9fb3e911307db15242900c）与本机全部 227 对图片和标签的字节摘要。开发训练 95 单蛛、68 单蟑螂、48 空标，开发验证 7 单蛛、8 单蟑螂、1 空标。两侧均无多框标签。这里只统计标签，未逐图判断漏标，也不能据此归因上一轮漏检。

本地 .codex-tmp/yolo-training/bugs-multiple-20261219/ 保存公开 CC0 来源缓存、frames 和 overlay。按观察者和历史来源筛选，复用既有盲审身份摘要，未查阅盲审图片。下水口记录命中历史观察者，墙面记录的两只蜘蛛分属两张图，均不纳入。看过 9 张候选、草丛及双蛛原图、4 张回绘。留 3 组 4 帧共 5 框。第 0 和第 3 帧同观察，同组保留。双蛛为室外近邻，足端相交需复核。5 张暂缓均不写标签。仍缺室内同框、可分辨的多蟑螂及多蛛。

本机运行 python -B Tools/verify_multiple_bugs.py --inventory 核查基线，python -B Tools/label_multiple_bugs.py 绑定来源、画幅与标签，python -B Tools/verify_multiple_bugs.py 核查分组、类别和坐标反算。首次去重误把当前原图与自身缩帧比较，改为两者都对历史样本检查后一起登记。再次构建输出摘要一致。未分集、训练、部署或独立验收。

采集时依次使用 collect_multiple_bugs.py 的 --queries、--photos 2.0 7.0 8.0 9.1 9.2 9.11 3.1、--photos 17.0、--photos 99.6 99.8 99.12 99.20 99.21。99 使用上批 mates.json。动态查询可能改变，禁止覆盖已冻结清单。缓存查询和照片未上传。

## SHA256

- Tools/collect_multiple_bugs.py  8638b22b2bd5b20b1009f8543f5bf7f45d29cfca4cb072bdd6f9bb9b29eed80b
- Tools/frame_multiple_bugs.py  aff02b4558f1dafc16709d7c39eac8342482b0004a455769c31a6bd40b171db0
- Tools/label_multiple_bugs.py  64e84a0e3076fcad499400ad4f48ff2da24eb2f7e9cda0df1b8f7e37a50251e9
- Tools/verify_multiple_bugs.py  cf983deceb50b95bf8300438acdd8e89b35a6210a949545814f323b1fe131c20
- Reports/bugs-multiple-20261219/coverage.json  99f32f18d1546a72cbe293cad232e974cb3b74bcff4906ffe059ca488e0086c3
- Reports/bugs-multiple-20261219/binding.json  e8965ba30d66065d7fb2c496c5dbda7ad5b7ceca5b5275e43f13364206736ea2
- Reports/bugs-multiple-20261219/labels.zip  9bf848452c8258b3c1a63a1190fb6bf13b74092a38367e685fb5100f4653b6c2
