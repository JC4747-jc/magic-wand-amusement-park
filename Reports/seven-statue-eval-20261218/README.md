# 石像评估样本 · 2026-12-18

来源为 mr/jc 59618a71b683d36b7ac03e20ed43eef8ecbe7677。筛查 42 张 Wikimedia Commons 实拍，保留 12 个账户的 12 张图。验证 6 张 6 框，测试 6 张 7 框。Statue 验证/测试从各 4 框增至 10/11 框，BronzeBeast 保持 6/7 框。文件页、作者、许可和标签见增量清单与 ZIP 内的 ATTRIBUTION.txt。回绘图沿用各照片许可。材质按来源分类，雕塑本身的权利未另行核实。

核对入选原图和标签回绘，框住人物及一体雕刻物件，排除独立底座。138508069 桂林双像分别标，16443446 仅标柱顶士兵。30 张 HOLD 未作负样本，包括半身像、同街道疑似另一视角 7923640、拼图和难以分开的群像。

对照旧图 old.jpg（本机 .codex-tmp/yolo-training/statue-places-20261217）、statue-places 和 statue-figure 回绘，未发现相同人物雕塑的其他视角。与 12 月 17、18 日旧清单已纳入记录比较，作者名称和来源组未匹配。新图 6 张、旧石像相关五批 16 张有坐标，涉及新图最近约 11.97 km。不能证明跨账户作者或雕塑复制品完全独立。正向与水平翻转最小 dHash 距离 11。

运行 python -B Tools/extend_statue_eval_20261218.py，依赖 .codex-tmp/yolo-training/seven-bugs-eval-20261218.zip（SHA256 6caa8c00e083211d75362f83a8a2c4df35c72c274e699ddcde56ee764fbf8c43）。同目录 seven-statue-eval-20261218.zip SHA256 03394d186309e197f98fc0b800e2a7645a0bfbb3336d4d30ed6280a6a37404bc。逐项回读 1433 项、CRC 检查、坐标还原、48 次异常标签拒绝。七套共 696 对（505/93/98），799 框、117 背景，历史 94 张保持隔离。未训练，待独立二审与 PICO 实拍。

## 文件 SHA256

- TrainingData/statue-eval-20261218.json  a7e90fb94b2b7aa4ab8ac8125cd3c6c21b48ff7e3f598d02aa33cf89df16366b
- Reports/statue-eval-20261218/statue-eval.zip  58cc58479debd89bb13b232069a7c5f21c3ced9d0bb3345283b64df0bec6979d
- Reports/statue-eval-20261218/review.jpg  29b7520bd4372d87695a29f1cea4556573445a42bc842ef83644729a9945ab76
- Tools/extend_statue_eval_20261218.py  7e5560aae1d24cd5da68daa58785074d3006fdebc78d826e0b571f5f6d9ace1e
- Reports/seven-statue-eval-20261218/index.json  ab10df33b0cb0f25d078bbba8870c82220e1455cd330c7e38d9f74e291e180d2
