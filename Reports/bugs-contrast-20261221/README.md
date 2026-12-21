# 深色蟑螂和浅底蜘蛛补样与回放

2026-12-21 19:21 +08，来源 d0f493af3e7aa008cb692efb1f339d7e7500337d，本地基线 8359a0cb。iNaturalist CC0 11 帧，观察者各异，核对来源与保留集元数据，原图对比 262 张历史开发图及 9 张衣鱼的视觉签名。未查看盲审图。使用逐物种采集顺序每三张留出首张，超时补采的两张接在同种已成功的两张之后。分配先于标注和推理。逐张看过补边帧和十框回绘。仅框可见足端，排除蟑螂长触角。双蛛 544267518 有遮挡和反光，暂缓，无标签。5 张训练候选和 5 张开发评估各含 2 只蟑螂、3 只蜘蛛。未加入训练，独立复核待办。

|开发评估 5 张|蟑螂命中|蜘蛛命中|误报框|
|---|---:|---:|---:|
|005097ff，0.399|1/2|3/3|0|
|185c2958，0.399|0/2|3/3|1|
|005097ff，过滤至 0.5|1/2|2/3|0|
|185c2958，过滤至 0.5|0/2|1/3|1|

新权重在训练候选侧 0.399 命中 5/5，开发评估中将 647738957 错认成蜘蛛（0.591），两版均漏掉纸巾遮挡的 640964060。两张均留在开发评估。下一步另找透明容器反射、局部遮挡的蟑螂训练正例，再对比原始 16 张、衣鱼和新增正例。只做服务端 SceneRouter 离线回放，样本少，不能代表独立泛化、双目或头显表现。未改生产配置。

采集时较大查询及部分单图超时，改用分页和更长单图超时。绑定文件保留来源、许可和摘要，labels.zip 仅适配对应的 640×480 帧。原始查询与图像留在 .codex-tmp/yolo-training。首次标注脚本导入 Path 失败，已改用 pathlib。根目录按顺序执行本目录 replay_sources.py、label.py、verify.py 已通过缓存复查，核对划分、标签反算及逐框得分。run.ps1 使用 contrast-20261221-r1，守护采样最低可用内存 6.003 GiB。原始 report.json 位于 .codex-tmp/yolo-training/artifacts/contrast-20261221-r1，resources.json 位于 Reports/contrast-20261221-r1。

## SHA256

- Reports/bugs-contrast-20261221/replay_sources.py  8016438865a012806aa1b8b69582299ff27fcee5bdbd2ff5c1d6f9fa56334854
- Reports/bugs-contrast-20261221/frames.py  c39d6001df24cc8a7b0bdc06487e920b281108a837a5dba46b632f3cd239ce0e
- Reports/bugs-contrast-20261221/label.py  83e1fa5bd271d957d3350322fe6a43324e37201fe5ebdb6659eaffce3123d89f
- Reports/bugs-contrast-20261221/binding.json  32d4351d62edef9fc54b7ab8671665f996f75cf87d7ef35758df4cc93e89b796
- Reports/bugs-contrast-20261221/labels.zip  edd1f208aedcca3a729f3f6c73f08e98364f912934730434ae4bca8b9cd1afe0
- Reports/bugs-contrast-20261221/contrast_eval.py  4daa57d620facca3526b8eaf17a3f4926ae857925dfef2840c9bbd78c7798ad6
- Reports/bugs-contrast-20261221/paired.py  425b72ca052fc81b7562811268aa4128b2c38783bf40031499393be7a1c75cc0
- Reports/bugs-contrast-20261221/run.ps1  3fc82711f6d1afbea532eb094d619a699339bf8ff28b5f6cd70467cbba3d1dea
- Reports/bugs-contrast-20261221/verify.py  f80cc6f4e1e21673678eafe0637376a85923b1cf42cf22ab6435a2244110c545
- Reports/bugs-contrast-20261221/evidence.json  d6d96de5184eca36d613a6f8eded417b9e3fd5eb664dab8fe332bdc1d3b2a3bc
