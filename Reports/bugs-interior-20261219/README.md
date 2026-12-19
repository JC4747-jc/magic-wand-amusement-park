# 室内虫类初标和七帧开发回放

2026-12-19 20:46 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 06870ef1182136af18de6556df1d1c5da73d57f3。

## 采集与边界

iNaturalist 公开 CC0、CC BY，原作者、许可代码、观察页、图片 URL 和查询摘要见 binding.json。仅本机保留查询和照片。10 组定向查询后按历史来源、作者、预留身份摘要和开发图相似度筛选。没有读取盲审照片。4 张大图下载超时，3 张换 medium 成功，车库记录换尺寸和换照片均超时，未纳入。若需重试，先确认该来源连通性。

实际查看 11 帧、两张双蛛原图、7 张回绘。11 个不同观察者。7 帧待复核，含墙角上下双蛛、白色边框处双蛛、纸板下单蛛和四张单蟑螂，共 9 框。其余 4 帧不写标签。按可见足端框选，排除蟑螂长触角及阴影。原图缩放补边为 640 × 480，所有坐标反算、哈希和来源重建均通过。未分集或训练，仍缺多只蟑螂分离同框。室内为观察记录及画面筛选，不能代表头显实拍分布。

## 三版结果

[运行报告](../six-win-val-insect-20261219-r3/report.json) 和 [分类统计](../six-win-val-insect-20261219-r3/scores.json) 使用 six-win-val-sourcebugs-20261219-r1 的冻结权重。真实 SceneRouter，CUDA FP32，3 版 × 7 帧 × 5 模式，另作离线同类去重。默认置信度 0.399，探测 0.05，同类 IoU ≥ 0.5 一对一匹配。每格为命中、误检、漏检。

|模型|默认640|离线去重|低阈640|补边960|原图640|原图960|
|---|---|---|---|---|---|---|
|早期|5/2/4|5/1/4|7/5/2|4/0/5|5/2/4|4/2/5|
|716|6/0/3|6/0/3|7/2/2|7/0/2|6/0/3|6/0/3|
|隔离|6/2/3|6/1/3|8/5/1|6/1/3|5/1/4|6/0/3|

默认双蛛各 3/4，均漏白框上方长脚蛛。716 两种 960 均 4/4。地砖小蟑螂各版默认均漏，低阈出现约 0.065 至 0.078 的预测。单蛛默认也漏。结合前轮室外多蛛 0/6，不能仅凭密度解释漏检，未调整生产参数。小样本仅供开发。守护器耗时 11.51 秒，工作进程采样最低剩余 RAM 6.04 GiB。

## 复查

本机 .codex-tmp/yolo-training/bugs-interior-20261219/replay.html。运行 python -B Tools/check_interior_bugs.py --local 和 python -B Tools/check_interior_replay.py --viewer 可检查原文件并生成页面。使用父提交 Tools/insect_replay.html，摘要 ae7004f2037db17c53e8102b4a246b220b6a20d497f3d27c93c17f0c46022a1d。node Tools/test_interior_replay.cjs 经 Edge 检查 126 个视图、291 个框、类别、统计、显隐和缩放，已看墙角双蛛截图。无网页参数时回放检查器使用报告离线重算。无独立验收或 PICO 验证。

## SHA256

- Tools/interior_bug_sources.py  079f49151ae2cf1f2c56d447662d9d73d37f1fec5623452e9d58c47cddfb5faa
- Tools/interior_bug_frames.py  7d45c513cabcf3a79c1ba1e4c6bdae2738a6a78b8293507316d38d1794ea53d7
- Tools/label_interior_bugs.py  48e2f015350b0cadd56d1bb3d50f26032f4385aef64cd30a1b22e87bac98a617
- Tools/check_interior_bugs.py  60be9c28dbf4be2d8b64931091a20a478fcdf487038715300cc417da67bc08e9
- Tools/replay_interior_bugs.py  09ff5041a6895c0bb4eb286449cc48fedfbce17579bf9f2578a26a7904b280f9
- Tools/launch_interior_bugs.py  a852ca633ef1015264f493ee0ea4f6f8d3c2be8dd423e33714697b33e7c33167
- Tools/check_interior_replay.py  efc90586d55471ddca3008462d2053578ab0d3511ccd667c7fa74209228f9e3d
- Tools/test_interior_replay.cjs  0145a37db8096cb897a574161fb1bf12863fe48c84130779e09604c6bc8c1e94
- Reports/bugs-interior-20261219/binding.json  267571dc7ee27acdf75d1c86ec1d9bff626452c88a8faff9ce4d4d551b3e5986
- Reports/bugs-interior-20261219/labels.zip  439e2deb992df33bca89cef3dc72ca45ac8d5b1d536ff45fff70de7f6c023e5a
- Reports/six-win-val-insect-20261219-r3/report.json  2d7ab544a716287ee9e34d71fa4077b335798ec907df69f070cdf000ff8f852e
- Reports/six-win-val-insect-20261219-r3/scores.json  f871d63f6f92515ed3890131a0719b1d68fd77101641a65ef5b866a723131a41
- Reports/six-win-val-insect-20261219-r3/resources.json  32385fad5da74b8edefc78f58c607564222cd636101e92550f08c1e2322160b6
- Reports/six-win-val-insect-20261219-r3/preflight.json  668d34715ae8b32803597cf24682ed54f5967dec18b0d69d39bac75008e90c74
