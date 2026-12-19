# 宠物奖励爱心上浮

2026-12-20，基于 mr/jc f9bc501e9864a792e2d1218d98f5189cd4e41b26。D 从同高翻滚改成 8 个主爱心分时上浮，各带 2 颗粉色和暖橙拖尾。施法时确定展开方向，爱心朝向沿用梦泡的观看平面。保留 32 个池位、24 个反馈物件和 1.6 秒时长，不改喂食、识别策略和亲密度。

![左侧原版，右侧新版，上猫下狗](comparison.png)

狗第一版虽通过数量及高度检查，近景仍有爱心相互重叠。第二版拉大间距、降低纵深差，猫狗两组共 18 帧已查看。猫耳和狗头可遮住局部爱心，主相机远景拖尾较小。猫、狗的局部高度跨度分别为 0.1351、0.1239，最小朝向点积 0.9256、0.9168。旧图按 [上轮报告](../pet-return-20261220/checks.json) 哈希校验。同机位按动作结束后采样，非逐帧锁时。

保存的 BridgeStereoFusion 经 Pet 按钮进入 ParkPet。猫用本地 YOLO11s 候选 55 次回包，狗默认 YOLOv8n 66 次回包。每组轮播 3 帧标定图，真实 CPU 检测和 TCP、桌面模拟手势及姿态。A/B/C/D、鱼或骨头梦泡、失跟三次重获、旧拳松开无重复、新 D 从 1 到 2 和 Reset 通过。未打包或验证 PICO。

工作目录保留 PetLiveRecognitionMetric.cs 另一版本。按提交版本将 PetLiveRecognitionMetric、PetLiveRecognitionChecks、PetLiveRecognitionHead、CalibratedParkReplayChecks 及 meta 放在 .codex-tmp/pet-hearts-20261220/Assets/Editor。既有 D 盘环境依次执行本目录 live.py dog 2、live.py cat 2，重跑另用新编号。verify.py 核验本轮编号的 1866 项输入、1840 项还原、回包和渲染哈希。最低采样可用 RAM 4.677 GiB。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  627a8e74208312e718fd3d9bb6d69a3bbfc955633215c00e49fe2ca3d6897e54
- Assets/Editor/PetLiveRecognitionMetric.cs  9449ef985f83e3121bf8cb035ad076d2ee18a3e102caa5a0c88131aac76d6fe9
- Reports/pet-hearts-20261220/run.ps1  7de10d9061655dae9d7f211746d3d5c8913c51f6bf3fe0d9ed31f4a03a08f9da
- Reports/pet-hearts-20261220/live.py  243198a9f72295cd4408c65d3157cde716ea294ccd5c7ca566b1fbe63850738b
- Reports/pet-hearts-20261220/verify.py  ec9a905a40534f401789cfd61c32a2ed329077c996afa917539384d1d7ef4a70
- Reports/pet-hearts-20261220/cat.png  2e94a34e6b2ebf3ccd195350b7807777d0d8c57892c42356234e683827152c73
- Reports/pet-hearts-20261220/dog.png  7835b73b562ee2f318abf28b26138420d74a48d043aa5b72a1f633a646efcb16
- Reports/pet-hearts-20261220/comparison.png  c0ee8af409d386996f0bdc57abedba250101289f4fd1c221bb077c654e6e2609
- Reports/pet-hearts-20261220/cat-result.txt  a21ea5214cc9286bbcc2e11c505b4b18a8d977d2490017cf87a9d06ab42dc7f5
- Reports/pet-hearts-20261220/dog-result.txt  fe0d298f5e38dce395623453b2a419d8c64aad26e8354ea454f1b5c4eb795a91
- Reports/pet-hearts-20261220/cat-trace.txt  4bcad3e373766ae90c93a01bc14a34923b6d78e200293b0ce97a3111b5f180a1
- Reports/pet-hearts-20261220/dog-trace.txt  8ceaa048e19a7415c626fd08bba2ffd48f3380fc610d9bb7893ae7c69a6afccd
- Reports/pet-hearts-20261220/checks.json  0821b00b09d00b2e6bb4ad0098870ec3da793047893bab9583924ab16b308505
