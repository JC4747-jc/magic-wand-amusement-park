# 虫类与雕像的开发路由去重

基于 mr/jc ac723fcf4a27c85ea31129865de6ecc2361d03dd 及[迁移训练记录](../transfer-six-20261218/evidence.json)。只发布工具、默认关闭的代码候选和复测记录。未变更 scene_profiles.json，未发布模型。冻结测试集未使用。

## 真实模型开发复测

在隔离 GPU 环境运行 Tools/replay_overlap_bounded.ps1 -RunId six-win-overlap-20261218-3，用本地已核对的两份 best.pt 和六套开发包生成运行目录配置。正常路由与 discovery 均在类别别名归一后、追踪前抑制同类 IoU 严格大于 0.5 的低分框。仅 bugs、statue 可显式设置 deduplicate_overlaps 为 true。置信阈值 0.399，输入 640，原模型 NMS 0.7，未改变 max_det。没有运行网络、PICO 或生产部署。

|类别|原误报|去重后命中 / 误报 / 漏检|
|---|---:|---|
|Cockroach|1|8 / 0 / 0|
|Spider|1|5 / 0 / 2|
|Statue|9|10 / 2 / 2|
|BronzeBeast|1|5 / 1 / 1|

36 张开发验证图，匹配结果与上次离线重算一致。使用同一 SceneRouter，单个辅助模型缓存，核对共 8 次加载的权重哈希及逐帧返回身份。发现模式两轮交替加载，核对每个场景的目标路由与跨轮 ID。详见[逐图记录](evidence.json)与[资源采样](resources.json)。

## 多目标限制

三张真实训练图仅作故障诊断，commons-7381214、commons-2131824、2ccf2343d8d6b899 分别有 2、2、4 个目标。每张在服务解码时只有一个框，每张命中一个且重复帧 ID 稳定。其余 5 个在本次新增过滤前已漏检，不能宣称多人或多物体跟踪通过。

验证照片均无多个标注目标。首次合成双目标尝试用 commons-13999583 镜像拼接，三帧均无框，-2 轮断言失败。-3 轮保留此失败案例并覆盖两个场景全部 33 张单目标开发图。每张横向拼接镜像输入并平移 0、3、6 像素，按类别匹配、左右各一个中心、不同 ID 且跨帧稳定计数。虫类 8/15、雕像 8/18，全部 16 组连续检出双目标时 ID 稳定。其余 17 组未满足连续双检。此处只测合成输入，不作为自然多目标精度。真实遮挡容易误合并，后续需独立实拍同类相邻、交叉和遮挡素材。

在 object-detection-demo 目录运行 python -B -m unittest test_overlap_policy test_scene_router test_discovery test_model_artifact，27 项通过，含混合共享权重、阈值边界、顺序反转、短暂丢失和过期测试。此组使用测试输入，不计入上表。

## SHA256

- object-detection-demo/scene_protocol.py  34470897e578a1caa9a63541cf2ed6e895416da94e520a4cc2d45dbaafab9ee6
- object-detection-demo/scene_router.py  40cd347bdf06a58266be18b7d0a1915554137c3412e4215c4675a16040737743
- object-detection-demo/discovery.py  5b3eca0f82f5f728286538a1306a0cbc8cd0aa809c931bc9a51dad467a8aa679
- object-detection-demo/test_overlap_policy.py  5afe457ac499cb9a2adb4291318dea6466161a6217d7e71726b4a354ee8a2a1a
- Tools/replay_overlap.py  581af51a756eede1a1956044083501cbd4664ecbe656ad77c8d287c2f041d232
- Tools/replay_overlap_bounded.ps1  664bcf4f9811c4f7a7024e8a89429901aa9b1a9b49cd90462eca790edd9f01d9
- Reports/six-win-overlap-20261218-3/resources.json  c5877cb3a2465028b9760cedb46c29924de84c5c1cdd7a113172cc251c739236
- Reports/six-win-overlap-20261218-3/evidence.json  cce64689c6d72ede2ef9501e00d44a059327f63dcb7f0d25b411c262843aa96f
