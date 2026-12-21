# 衣鱼负例纠错训练与同图对照

2026-12-21 19:11 +08，父提交 2c67b714d47ce84ee01bfadb60e83f62d4054325，本地基线 8359a0cb。新增 6 张训练负例，217 张训练图，16 张原开发验证图逐项不变。新增 3 张只用于训练后开发对照。原负例 710617067 保留开发验证。两侧加载器核对图像、标签、框及成员摘要。起点、选权数据、超参数与 bugs-win-source-20261219-r1 一致。训练批次数由每轮 53 变为 55，单种子结果不能单独归因于某张照片。

首次试跑命令误改文件名，未启动进程。纠正后 1 轮 55 步和 20 轮 1100 步均通过守护与参数变动检查。正式任务 140.74 秒，采样最低可用内存 4.829 GiB，显存 4252 MiB。最高开发 mAP50–95 从 0.62253 升至 0.67437（新第 16 轮）。最佳权重 SHA256 为 185c29586ab0f07fee5f845fe6daccf7bc648996916d4ab27a331347bcaa5f1b，仅留在本地。

|原 16 张，按类别 IoU ≥ 0.5 匹配|蟑螂命中 / 8|蜘蛛命中 / 7|误报框|
|---|---:|---:|---:|
|旧 SceneRouter 0.399|8|6|3|
|新 SceneRouter 0.399|7|6|0|
|旧按 0.5 过滤|8|5|2|
|新按 0.5 过滤|7|5|0|

710617067 的双类误报与 767115733 的重复框消失。新漏检 665739413 深色蟑螂和 15772326 白底蜘蛛，已查看两图。原漏检 63872375 新得分 0.462，未过 0.5。新增开发评估三张均无框，训练负例 738851333 两个误报消失，训练侧单列。未调整阈值。候选保留，未部署。下一步补不同来源的深色小蟑螂、浅底长足蜘蛛正例，对照漏检。数据初标、开发选权及离线 SceneRouter 回放不证明独立泛化、Unity 双目或 PICO 表现。

根目录 Tools/silver_fit.py 生成 .codex-tmp/fit-silver-20261221.ps1 及同名 Python 工作脚本。试跑和正式运行分别使用 bugs-silver-smoke、bugs-silver，运行名见 evidence.json。Tools/silver_compare.py 生成 paired.ps1 和 paired.py，运行名 silverfish-paired-20261221-r1。Tools/check_silver_fit.py 加该运行名复核。原始 report.json 和 best.pt 见 .codex-tmp/yolo-training/artifacts/运行名，resources.json 见 Reports/运行名。复核复用已存在结果，禁止覆盖运行目录。

## SHA256

- Tools/silver_fit.py  42aec7033b3db5a241d6ce3a41d2560389513eb72f7fd4238ec95b6dac2a8a33
- Tools/silver_compare.py  2ef60ec03b34b74a32be6b3ba0f498b4bb3d7dad18033fc6eef30888f847c077
- Tools/check_silver_fit.py  241b730c318e7847a7b0349607cd8156c74d57844ceba510984f0b606c06765b
- Reports/bugs-silver-fit-20261221/candidate.json  13589647bc9a05bc525e627cfa4da6d5d94e9e95b137835c9c60f890f3962dea
- Reports/bugs-silver-fit-20261221/evidence.json  b67b971fdb3b734bc2405cf02d6fd897f7485adf1e0879cc97cb3f437df6e966
- Reports/bugs-silver-fit-20261221/thresholds.json  f6afbe34c9fe8149453f771bf3c5d0b537570635ff3d2b39e5bcabaa1e6007a1
- Reports/bugs-silver-fit-20261221/paired.py  1982e065d852f4b6c875c5559d515c9398ffe8cd9f36978052e76c4d02f646d8
- Reports/bugs-silver-fit-20261221/paired.ps1  d0ede502848541b4f8eb9f6a1a0a5f82edbc5b5f22527fecdf93398e70c27ca7
