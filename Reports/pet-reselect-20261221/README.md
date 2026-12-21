# 宠物主动重选与交叉后的 ID 隔离

2026-12-21 21:22 +08，源 3398644d2609f9545ca96e024a6f0312baf35c13。修改 PC 端 scene_protocol.py 的 InstanceTracker。猫犬框匹配有歧义时，删除参与竞争且本帧没有明确归属的旧轨迹，避免重叠后旧 ID 再次绑定。保留明确匹配和普通空帧恢复。默认权重、TTL、Unity 运行时代码均未改动。

## 主动切换

[上一轮夹具](../pet-switch-20261221/README.md) 加新 PC 代码，Unity 编辑器 BridgeStereoFusion → Pet，真实 YOLO occlusion 736 DEV_ONLY，桌面合成手势及姿态。两次空检测后连续三帧定位另一物种，主动指向捏合、保持及松开未施法。新握拳张开只奖励新选中目标。原目标回来不会自动抢走选择，明确再次捏合后梦泡恢复，重置原目标未清除另一只的好感度。猫起始 53 次回复，狗起始 52 次，均通过。已看恢复主视角，鱼、骨头可辨，宠物偏小。每轮场景路由 9 项单测通过。

早期 r4 错误延长了丢失预览断言，r5 在奖励动画完成前读取好感度。修正检查时机后使用 r7 双向验证。运行 live.py cat 7 occ736 及 dog 7 occ736，再用 verify.py 检查本地日志。

## 交叉测试与局限

cross.py 用合成框复现两个目标合并再分离。原 ID 序列 1、2 → 3 → 2、1，修改后分离产生全新 ID。覆盖猫犬、输入顺序、明确邻居、空帧、超时和非宠物对照。不能推断真实交叉录像中的身份准确率。

复用 pet-size 的两权重两尺寸各 10 段真实检测，按发送时间离线逐段重放。40 组中 39 组 ID 序列不变。716 权重 736 尺寸的 cat053 里，真猫后 3 帧 ID 仍为 4，重叠误报的犬框也连续获得 ID 5，可能导致误确认。仍需单独验证跨类别冲突，未做新 Android 包或 PICO 验收。

![猫重选](cat-occ736.png)
![犬重选](dog-occ736.png)

## SHA256

- scene_protocol.py e3d274060efcd35a488a7178945685f3af37966af0a11d1927dddb47c6dc53f6
- live.py 5f0241157f9254f7505388bb9aac1548bfc491f76c763cbe8e2e36c792b20297
- run.ps1 084ef3019eb9c9c5119e8a41d7a93f639f21844a3a590179426ac2255ee94136
- tap.py 2adcf0a7edc1ca169a7a4eaa49f3a405984ccccf04d04cb74d2bcc650296f4f2
- metric.cs.txt 37e0da0f61e7a46aeb4436f022d43f594f4569e00bc5028cd39ccb7550b17087
- verify.py 3092827144031840503517a0014256d9c61ad7562685643bcf1ef49c63a460de
- checks.json c8b87c570eeb332cac09e65917f3d18658488c1d25329c84ee14bd19f710a87f
- cross.py 03de6af7028714482735f2a66fa33948e7949f7ab19b8ba65f807ae0c56d09e3
- cross.json bc19824afdd4b83290ce111583237be2b5e18dc545347f7d2d9bb32b6ced17e0
- cat-occ736.txt 307e62b65fdd50500a7b12bbe5864821fecba023cbfffa677dfa7675c79f726f
- dog-occ736.txt 0b1d85d086fbe673edb3c81844796fcfc5d544712ec7cded8ea5038c05cdb400
- cat-occ736.png 04622f997bcb754974fa1ce6d9204025aee8a56bf76b34e9d9854aa7da4c0b0d
- dog-occ736.png 3eca427b78c3fe4d4461a14ced5796992b7dd4d129920685d4aa6cede8f3bbf7
