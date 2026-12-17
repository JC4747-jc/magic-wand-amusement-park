# 窗台盆栽和整树补样

2026-12-18 +08，来源 mr/jc 1e3da97b8f2a10f9265d4b07caa5bcac1b8d59c4，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。仅交付开发标签、脚本及验证记录。未训练或部署，独立二审和 PICO 未验。

从 37 张 Commons 照片中查看并框选候选。按可见花盆与枝叶、单个窗台花箱或整树轮廓标注。初选 14 张，54271144、100020034、35903470、48433391 与已有图同源且相似距离为零，已排除。最终 7 张盆栽 25 框、3 张树 3 框，61683 次比对无冲突。清单保留原页、作者、许可和文件哈希。API 和图片位于本地 .codex-tmp/yolo-training/trio-20261218，原图不随提交分发。

Tools/prepare_distance.py 生成增量 labels.zip。Tools/review_distance.py 基于本机 614 页、D 盘缓存与新增图片生成 .codex-tmp/yolo-training/six-review-624.html，SHA256 5a23c04f3bb8ace7de4489081e7f629b2e204a2efc17029fa5649f8f2e107f9b。复核队列 480 训练、48 候选、96 验证，共 758 框。旧 614 压缩包不变，90 张冻结测试及 29 张隔离诊断均未加入。Node 配合 Playwright 执行 node Tools/test_review_distance.cjs --preview，Edge 独立上下文解码 624 图，核对新增框坐标、单框切换、614 版记录导入、冲突拒绝、导出、重载及筛选。十图叠框初查已看，重点二审 16990200 和 20070684 的窗台花箱、36175795 底边与 156765935 右侧截断。

Tools/probe_distance_bounded.ps1 -RunId six-win-compare-distance-20261218-1 和 Tools/check_distance.py 在同组新增候选上回放，640 输入、置信度 0.399、NMS 0.7，同类 IoU ≥ 0.5。最低采样可用 RAM 6.111 GiB。非独立验证。盆栽现用 TP/FP/FN 为 16/2/9，迁移 14/7/11，重叠过滤后分别 16/2/9 和 14/5/11。整树候选 3/0/0。盆栽上限 8 与 16 的汇总相同，36175795 共 12 个目标，现用返回 6 个，迁移 7 个，均命中 6 个。无需据此调整生产上限。后续优先核对密集小盆栽和头显拍摄距离，保持既有权重。

## SHA256

- Tools/prepare_distance.py  068419f231ac211747d6704ecaab9f2368663b929df5ba96de8cc9f9e4fdbf68
- Tools/review_distance.py  0c18163a2366ee6d10a196f094a257e8cba3dd11ecdaa25b6321e4a87ad0d506
- Tools/test_review_distance.cjs  3e55efba93a97deadd99ad1c6ef18d3a83bd092634dd62117a5cc585d3328210
- Tools/probe_distance.py  9e65c026d2a96c82c2f8daa96492e6becd0062104538b883638dae7dee655678
- Tools/probe_distance_bounded.ps1  e9294b809db4ea9fdc115852f5eae18fce6eaccdf19a1c1e032b0115b1bbb2d8
- Tools/check_distance.py  1d7fa92a9396826d7d4b3354a1d76298740c337070710c8ebe45689ed00e9b5b
- TrainingData/distance-20261218.json  93b6ce23080f8777d1662fcf11c2e57b180c533215b1a3ecce3efac69e83dd50
- Reports/distance-20261218/labels.zip  11caf9892d6c0edeae84ad44a6bff1f671a49d31e7dbde05896af11741010061
- Reports/distance-20261218/audit.json  2f04decb6738f54b6210e560a21ef9db254aef19ade664b1e13f916f7d683ec3
- Reports/distance-20261218/delta.json  a3ce85738bc0c974a49bd82ac5c2883496ff0712756d37eba65cdafe701459d2
- Reports/six-win-compare-distance-20261218-1/resources.json  43d52c6f99eef690f9581f866c30718923f9e6bf002ad3f801105f1eceb1c673
- Reports/distance-20261218/comparison.json  c7ac2d27ece6db85a47ae6cf0fad3d27a78ebc77b7a9d9955986ec392893a859
