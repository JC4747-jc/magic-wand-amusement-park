# 宠物 · 同一只狗的重复框与远景猫诊断

2026-12-21 20:43 +08。基线 32482c23f773e49579f2d3f14c7e72ef03d7b859。查看 dog023_04 第 14 帧，只有一只狗。0.471 的框缺少尾部，另三边与 0.586 的框接近。仅宠物直达及发现路由中的 Dog，在跟踪前过滤弱内框。要求面积至少为大框的 60% 且小于大框，内框至少 97% 被覆盖，三条边偏差各不超过大框相应边长的 4%。同分、不同类别及相邻目标保留。真实多犬遮挡下仍可能合并目标，待现场验证。

使用真实 CPU YOLO 和本地 PICF v2，每轮 78 张。上轮 18 张 JPEG 推理框逐项复现，修正后仅上述一帧少一个框，其他 77 张类别、坐标和置信度均未变。22 项单元测试通过。另对 [36 张左眼场图](../pet-stereo-source-20261121/README.md) 和 [24 张追加场图](../pet-tile-20261121/README.md) 使用已有人工框。以下按 IoU 至少 0.5 依次记为同类匹配、仅异类匹配、未匹配。每类 30 张，属于已看样例，同一动物有重复帧，未作独立精度验收。

| 输入宽度 | 猫匹配 / 异类 / 未匹配 | 狗匹配 / 异类 / 未匹配 | 78 张 TCP 中位 ms |
|---|---|---|---|
| 416 | 8 / 8 / 14 | 30 / 0 / 0 | 44.71 |
| 512 | 11 / 12 / 7 | 30 / 0 / 0 | 54.08 |
| 640 | 11 / 13 / 6 | 30 / 0 / 0 | 70.75 |
| 768 | 12 / 12 / 6 | 26 / 0 / 4 | 90.15 |
| 640 加内框过滤 | 11 / 13 / 6 | 30 / 0 / 0 | 69.59 |

继续保留 640 和 0.399。单纯放大输入会丢失狗匹配，未解决远猫识别。基线直接运行服务，候选走 Start-ParkBridge.ps1。同机依次运行 compare.py base640 640 等四档及 compare.py candidate，再运行 verify.py。tests.txt 来自 test_overlap_policy、test_scene_router、test_discovery。原始回包与资源记录在本地同名子目录，素材仅供本机研究。本轮未运行 Unity、Android 或 PICO。

## SHA256

- object-detection-demo/scene_router.py  16a0c81a3fa0031d651b0b173f18c7a2f1a3ab7bc029d613799cba51ec7f4da8
- object-detection-demo/test_overlap_policy.py  1c89b5aeebcbb150610ef6573c6fa1acaee6f4ae99e914280f801baf683bc16b
- Reports/pet-box-20261221/checks.json  ce759c3facdca4b8e782d7cde71fb8597302d80cbad348e95ac9276b90a97deb
- Reports/pet-box-20261221/tests.txt  5dc6b4a7fbec3ef242c34780493d0e1f901d9e53acea8020a5173891a719d360
- Reports/pet-box-20261221/compare.py  1ed8384daf1f09a9e70e08a0a6987abcdcfbbcf5a51c11161cc41e46c4b22e55
- Reports/pet-box-20261221/verify.py  d66f779935c24eae3a470b8e848d72ca76d12908cd7e5a21fde51ee73f66fee0
