# 漫画宠物 · 空检测和异类目标切入

2026-12-21 21:16 +08，来源 dc14be2c74211d980e122d7e199ec92c9fda1202。生产输入沿用 [梦泡恢复](../pet-resume-20261221/README.md)，正式 BridgeStereoFusion → ParkPet，PC CPU YOLO 遮挡候选 736 DEV_ONLY，未换生产权重。Unity 编辑器内头姿和手势为合成输入。

| 原选中宠物 | 服务回复 | 空结果 | 切入目标 | 返回原 ID |
|---|---:|---:|---|---|
| 猫 | 52 | 2 | 犬 3 帧 | 鱼、好感度 1 |
| 犬 | 52 | 2 | 猫 3 帧 | 骨头、好感度 1 |

每次回放在奖励后重开梦泡。重复发送同一张无猫狗的耕牛背景图，YOLO 连续两次返回空列表，接收端 NO_TARGET 隐藏旧宠物并拒绝 A。随后换入另一物种的三张标定双目帧，在第三次定位后开始跟踪，确认新 ID 无漫画样式、好感度为零、无梦泡且未抢走选择。原目标返回后按原 ID 第三帧恢复，旧握拳松开没有发奖，新握拳张开仅加一次，重置通过。已看主相机截图，恢复图案可辨但偏小，犬截图显示仍跟踪两个目标。未测试用户主动重新选择、同种遮挡交叉、长时间丢失或 PICO。

第一次用 0e428d64951ff7db，实看是羊和骑乘者。Unity 缩放重编码后服务误报 Cat 0.675，导致空检测试失败。该张没有配套双目，首次接收时缓存仍为前一对图，深度结论无效。保留误报证据。r4 改用 373eb7cd1849a39d，先断言空列表再送接收端，另一个物种使用自己的标定和双目。背景来自开发训练集，不用于独立性能验收。

本地复核依赖原始回放夹具和 six-dev-652。live.py cat 4 occ736 和 live.py dog 4 occ736 分开运行。版本参数 3 可重测羊的识别，现有保护会在非空时提前退出。verify.py 依赖 r3 失败记录和两份 r4 日志，核对输入哈希、顺序、ID、恢复曲线与结果。原始照片和权重不上传。

![猫](cat-occ736.png)
![狗](dog-occ736.png)

## SHA256

- live.py a54564c8cdeecd6834b342511ee35536cc966bfcc704421dac63e49d48d31086
- run.ps1 084ef3019eb9c9c5119e8a41d7a93f639f21844a3a590179426ac2255ee94136
- tap.py 2adcf0a7edc1ca169a7a4eaa49f3a405984ccccf04d04cb74d2bcc650296f4f2
- metric.cs.txt 7cdb24c61e8cfbc4320a4e6a58f8663e4b47fed972adadf91808b6ed5dce1253
- verify.py ad474d48b1a9a5ebcad9b4431bfb99f5284e79d82164cde8e8fee301e871504c
- checks.json e628c7cc8dcb04a9b5f7c392192514feea2ac4c3e858161da0b14c999218f496
- cat-occ736.txt fe9d34ef3e678e371b77c69d3eba8e8230a6af45046f2f1e699b800e239247c0
- dog-occ736.txt 4cfd6f5c6274f2e205e9101e60d754175c09162c3b92827b7905a857d90c4177
- cat-occ736.png e09d28422719a48957bf09db37d79e467e35146a9f28b8042b1edf0f6c77e2dc
- dog-occ736.png 71e88186818d29da9c7e1a7b4be35c74b30f445b7c9d88f8bfda8f3eb85b65d5
