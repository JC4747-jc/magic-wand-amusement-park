# 宠物梦泡和亲密度在失跟后的恢复

2026-12-20，基于 mr/jc 1bb6e8e2f8909905436c39fa50b9055a2a76b7da。工作目录 PetLiveRecognitionMetric.cs 有另一版，保留原文件，以该父提交为底在 .codex-tmp/pet-return-20261220/Assets/Editor 隔离修改。仅扩展编辑器验证。两次由 BridgeStereoFusion 中的 Pet 按钮进入 ParkPet。原始 JPEG 发送、TCP、CPU YOLO、双目深度与独立 LiDAR 参照。每种动物轮播 3 帧公开标定照片，桌面姿态和手势为合成输入。狗 66 次回包用默认 YOLOv8n，猫 55 次回包用已有本地 YOLO11s 候选。未改生产配置、模型或 Android 包，未经头显验证。

依次 A 描边、B 开梦、C 戳破、D 增加亲密度、B 重开。在 1 点亲密度和鱼或骨头梦泡显示时开始握拳，停发约 0.9 秒，失跟后隐藏且拒绝施法。检查前两次观察不提前显示，第三次观察恢复同一对象、同一梦泡内容、描边与亲密度。恢复时继续握拳再松开不触发，重新握拳张开只奖励一次到 2 点，随后 Reset 清除。已查看 cat.png、dog.png 共 18 帧。主相机中目标较小，近景奖励爱心侧视重叠，需进一步优化。

本机在仓库根用既有 D 盘环境执行 live.py dog 1 和 live.py cat 1，依次调用有界启动器。重跑使用新编号，verify.py 固定核验本轮编号。测试脚本和 meta 按提交版本放在上述隔离目录。检查 1866 项输入、1840 项还原、服务和 Unity 资源报告、回包身份、动作顺序与截图。最低采样可用 RAM 4.447 GiB。详见 checks.json。

## SHA256

- Assets/Editor/PetLiveRecognitionMetric.cs  6ababf54574a5299d2f7088ac1c6378d5501ceb5a48de7193bfc60cd2ac526eb
- Reports/pet-return-20261220/run.ps1  8f655d79600db6d0d2f282c43aa3472ac30598b9a4545536cffb70731bf1a2fe
- Reports/pet-return-20261220/live.py  a5449eeedfc9d67eb3be14348f6fd29e84c1bbff951712931977a9889aff8dd5
- Reports/pet-return-20261220/verify.py  119e339dc6dde580b04b78597d9868c8ce071a385fc35ab1bcc29916f6a3a4e8
- Reports/pet-return-20261220/cat.png  5a113b6f3b0df1bb9fea82fd3f98f5666e7950407fc2bf91abd3ef670b9fda52
- Reports/pet-return-20261220/dog.png  fda4b7c159f1a564a2c919013bca28f870becedb92f4bd214cbf30963353f810
- Reports/pet-return-20261220/cat-result.txt  a21ea5214cc9286bbcc2e11c505b4b18a8d977d2490017cf87a9d06ab42dc7f5
- Reports/pet-return-20261220/dog-result.txt  fe0d298f5e38dce395623453b2a419d8c64aad26e8354ea454f1b5c4eb795a91
- Reports/pet-return-20261220/cat-trace.txt  7bf9ba099e340b1c9bb54c93095729ffae1f2e8cae0b21312ee34f3bb2259772
- Reports/pet-return-20261220/dog-trace.txt  81eafeccab932dee8c3f748150f746d346c39ea52b81e6fe4f4e3eef43607556
- Reports/pet-return-20261220/checks.json  4d7221201cbda51bccc64c8c79f444eeb8d424efd982e60e36497ac8fbb110cd
