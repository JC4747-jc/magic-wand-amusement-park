# 猫狗识别配对核查

2026-12-18 08:38 +08。来源 mr/jc 378b2832342ccde7e00f45af73cfa443aed8c467，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。六份服务脚本与来源提交统一换行后相同，配置文件其他场景有差异，pet 配置一致。保留默认 yolov8n.pt。yolo11s.pt 仅用于离线对照。两份公开权重均未在本轮训练。

在具有对应本地数据及权重的机器运行 `pwsh -NoProfile -File Tools/compare_six_bounded.ps1 -PetPair -RunId six-win-compare-petpair-20261218-2`，每次使用新编号。输入为 six-dev-652-20261218.zip 的 pet 子集，逐张核对 pet-scope-20261218/audit.json 的图像与标签哈希。comparison.json 记录输入摘要、模型、源码、每帧预测与耗时。使用 SceneRouter.infer，640、FP32、置信度 0.399、NMS IoU 0.7，pet 路由将通用配置的 max_det 1 覆盖为 8。同类按置信度降序以 IoU ≥ 0.5 一对一匹配。另行复算了逐图匹配、分组总数及延迟。包含开发用遮挡候选，未使用冻结集。

|分组|YOLOv8n 命中 / 误报 / 漏检|YOLO11s 命中 / 误报 / 漏检|
|---|---|---|
|train 104 图|81 / 15 / 30|91 / 16 / 20|
|valid 16 图|17 / 1 / 11|21 / 4 / 7|
|其中验证猫|9 / 1 / 6|9 / 2 / 6|
|其中验证犬|8 / 0 / 5|12 / 2 / 1|
|跨组猫犬同框 27 图|36 / 5 / 26|44 / 10 / 18|

跨组空标注 20 图中默认误报 4、8、106 号，候选误报 4、70、85、106 号。已查看原复核页对应缩略图，4、8 为羊，70、85、106 为兔，未发现明显猫犬。保留为空标注难负例。106 为验证图，禁止回流训练。另测 Total-Recon 左图猫 180–182，默认三帧均报犬，候选均报猫。犬 147–149 两者均报犬。六帧仅作诊断，不计入表格。

RTX 4050 Laptop 单轮串行，默认先跑，各预热三次，120 图同步计时中位 / P95 分别为 9.17 / 13.86 ms 和 10.54 / 15.75 ms。仅服务调用，不含解码、网络、Unity 或设备。资源采样最低可用内存 5.523 GiB，任务树最高采样 1337.86 MiB，未触发停止。独立二审、实际交互误触、Android 和 PICO 均待验。下一步优先复核开发集猫漏检和羊兔负例，禁止按验证集调参。

## SHA256

- Tools/compare_pet_dev.py  dbd22e6f40acd4c800430518faa9900dcf2d4f5b9c3de0b9361a2169b252a929
- Tools/compare_six_bounded.ps1  966b4bc1bf9669fe9b5216b8e7cf48f0e16c172e05c0b07c48a0b8d582893c4e
- Reports/six-win-compare-petpair-20261218-1/comparison.json  8806ccd32456e7d76f7d74bb3154b6f24a44be344f0c25a116e2615d12dbfb19
- Reports/six-win-compare-petpair-20261218-1/resources.json  54028f349d1bc2284f5f0e55d3330780ceaafa8378812f19e759c3d0786362a2
- Reports/six-win-compare-petpair-20261218-1/preflight.json  4e209cc0cbe4e4a3f0efe8c7113b8af87006b30891c29c0098429cab911eddab
