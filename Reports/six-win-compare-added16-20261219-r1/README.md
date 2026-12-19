# 新增16图的识别诊断

2026-12-19 22:07 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 135d54f7dda199a4ae62387ce8d3f376260e4379。输入为[开发候选](../six802-20261219/manifest.json)末16张，卧室13框与铜兽8框。标签待复核。本轮按同类 IoU 至少0.5、置信度降序一对一匹配。

|模型|命中|误报|漏检|
|---|---:|---:|---:|
|家具配置 yolov8n|10|0|3|
|家具 indoor-fit|11|2|2|
|家具 occlusion|11|2|2|
|家具 transfer|11|2|2|
|雕像 pose|6|1|2|
|雕像 rider|6|1|2|
|雕像 pack|5|0|3|

完整15组权重摘要、训练记录摘要、服务文件哈希及逐帧输出在 comparison.json。audit.json 含所有计数及56个出现误报或漏检的模型与图片组合。检查了其中4组的10张异常回绘，位于本机 .codex-tmp/yolo-training/artifacts/six-win-compare-added16-20261219-r1/review.png，青色初标，橙色预测。

- 家具配置检出8张床、2把椅子。37788135 漏前后两椅，74088171 漏右侧椅。indoor-fit 检出4把椅子，但把64265394的床当作沙发，74088171还多报一张床。
- pose 漏37813549的龟和49622869的猴，61469529重复框。rider 漏33523352的犬，把49622869的猴连底座框成 Statue。下次优先核对底座、裁切及遮挡，不能仅凭本批替换默认模型。

Tools/launch_added16.py 从固定摘要的 compare_six_bounded.ps1 派生脚本，用 -Detail18 选择替换后的 probe_added16.py。只读802清单指定的新增16图。CUDA 单模型顺序执行9组家具、6组雕像，每组8张，实际走 SceneRouter 和 run_yolo_predict。输入640、置信度0.399、NMS IoU 0.7。settings.max_det 为路由前默认值，场景覆盖为家具8、雕像32。外层9.14秒，采样最低空闲内存6.152 GiB。Tools/check_added16.py 复核来源摘要、逐类匹配和框。

未训练，未改生产配置。雕像默认权重仍为空。未用盲审图片。ADB无设备，未通过 Unity 双目链路、独立集或 PICO 验收。

## SHA256

- Tools/launch_added16.py  7448e9e68a98aa97079ffa9adcac2f2752d073b1f65a0ec4b2a368d92b7f1a12
- Tools/probe_added16.py  1219e2ae3fd9ef5ca47b2c21e7cd5c25ff79a0d1f2fd1863cacbcf384be8e720
- Tools/check_added16.py  73b736bfb0246edf2e727d2f7ef48dec6525ef9762020ab0fff948003d9ca7ae
- Reports/six-win-compare-added16-20261219-r1/preflight.json  0afce1496c536f9e8cb29212439d20e528a14773b17483d3738d03f42618bb00
- Reports/six-win-compare-added16-20261219-r1/resources.json  552b15ab151600c31c9a39c3f46ffd9019a59a45f2cb1b958a042ab182ac51a2
- Reports/six-win-compare-added16-20261219-r1/comparison.json  65de8101c70d8150d1b77a95a69cf15a8f970f424eefdaf4f5d9c1a640cae567
- Reports/six-win-compare-added16-20261219-r1/audit.json  14c419e5c505ab8a1bb1cb924871b23f2d8c54e994fef9bc1e02a791e956496e
