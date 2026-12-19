# 非火机联合复核 · 蜘蛛足端与贴边盆栽

2026-12-19 15:22 +08。基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，mr/jc 父提交 d37bafec84ab17e9c6ce67df00d20bef13739159。仅发布工具、分组及复核证据。照片、含本机路径的页面、浏览器记录及权重未上传。

在具备既有本机输入的仓库根目录运行 python Tools/review_legs.py，再用 Playwright 和 Edge 运行 node Tools/test_review_legs.cjs。前者从已固定的 728 条页面和上批初标构建 .codex-tmp/yolo-training/six-review-legs-737.html。SHA256 e22e506ef2ae0d5cbd3dd2836d359de480672a0266a35f27659e0d15dcad6592。新批 13 张均纳入排重，共 856 张。9 张近摄进入待复核，另 4 张未标注且不作为背景。734 张照片共 737 条，696 个来源关联组。尝试把 f7e5307116d5c3a7 两条拆到训练与验证时 guard_split 拒绝。

逐张查看贴边盆栽 9 张整图，11 框保留，见 edge.json。Edge 测试通过，检查两个队列 18 条的图像尺寸、框坐标、旧记录导入、临时浏览器清空存储后再导入、同图双任务记录隔离。查看了 checks.json 中两张本机截图。测试记录仅为模拟，未代替独立复核。

Open Images train 请求前 16 MiB 在 28 秒超时。仅扫描已收到的 11004216 字节内完整行。候选 001b98875c4f38ee 与 856 张的最小感知距离 18，原图模糊，同一区域标签重叠且未核实作者，隔离。不能用于训练或当作补齐远景的证据。后续如续取应先确认传输速度及作者索引可用。未训练或启动 Unity。

## SHA256

- Tools/review_legs.py  2e9f24d6611b4c5ebcb9c0dca55f57cbaa40a27e34c73574ccfc74ce4c787abb
- Tools/test_review_legs.cjs  7c2678ad492c3396ec1b8c9a42e4456a715698d5eb006fcad9512cbfb5bf4a16
- Reports/review-legs-20261219/groups.json  ee4909af50f1081cdfb95930e1219dee05e78510a5105094031d6c0c782a61ff
- Reports/review-legs-20261219/edge.json  d7bb50722f20a1dd4efd44708a92f350681084000e350336a0380c5ab8a42212
- Reports/review-legs-20261219/checks.json  2e7f864f4ddc222a752d303714de1f98644484629420a59470ec12646fecfd7a
