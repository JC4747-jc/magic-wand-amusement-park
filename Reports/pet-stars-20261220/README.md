# 宠物梦泡星光

2026-12-20 基于 mr/jc 7947edb2d4e9c6c168ed009dc5297c6284256202。B 画圈后 8 颗主星和 8 颗延迟小星随梦泡旋转。C 横挥后 10 对星从破裂位置散开。复用 32 个池位、1.6 秒寿命，保留单独触碰反馈与 D 爱心。

![左旧右新，依次为猫打开、猫戳破、狗打开、狗戳破](comparison.png)

旧图按上轮 pet-hearts-20261220/checks.json 核对。动作后同机位采样，未锁定同一帧。狗 r1 上沿裁星，C 以移动头部测半径失败。r2 收小半径、降低抬升，B 对梦泡、C 对星群中心测半径，检查星数与朝向。看过两组共 18 帧和对照图，狗头局部遮星，远景小星偏细。未逐帧衡量运动轨迹。

BridgeStereoFusion → Pet，标定三图轮播、真实 CPU 推理及 TCP、桌面模拟手势与姿态。狗默认 YOLOv8n 65 次回包，猫本地候选 YOLO11s 56 次。A/B/C/D、失跟恢复、避免旧拳重复奖励和重置通过。未做 Android 打包或 PICO 验收。

保留工作区另一版测试。将本提交 PetLiveRecognitionMetric、PetLiveRecognitionChecks、PetLiveRecognitionHead、CalibratedParkReplayChecks 和 meta 放入 .codex-tmp/pet-stars-20261220/Assets/Editor。既有 D 盘环境顺序运行本目录 live.py dog 2 和 live.py cat 2，重跑换新编号并同步 verify.py。verify.py 检查 1866 项输入、1840 项还原、回包及图像哈希。最低采样可用 RAM 4.585 GiB。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  f5a7e86714200cddb7ea0d3293d9d2dd72c6e346c5fa66d29e3d18cee8000c44
- Assets/Editor/PetLiveRecognitionMetric.cs  497475abffea1110307a423e27daa013fa2de784b0eeff102bbd9662fa629c1c
- Reports/pet-stars-20261220/run.ps1  b620846b86bce652fc9b43790df50e6c419635ba55c946e3a7e96f8a905079c6
- Reports/pet-stars-20261220/live.py  049dcdab96d1ac9072aad3a081fa94ae7be5697e914cb180cd036a52cb542a42
- Reports/pet-stars-20261220/verify.py  5223a38936ba49742f7d86e6b639f128003c258a5156da9f98927d29b7d64e0a
- Reports/pet-stars-20261220/cat.png  39045022e1b1bb88f35a5bb0cb29123885ef4633d44831639aae35824834b6ba
- Reports/pet-stars-20261220/dog.png  cde6503e9012a2ee06f708d4aa682b619acfe1c26782f25a3cc3b920d1d760e0
- Reports/pet-stars-20261220/comparison.png  3dcd99edfbb86922435ca76e82db727ce25690e18ca957fd8d8bea47146aae58
- Reports/pet-stars-20261220/cat-result.txt  a21ea5214cc9286bbcc2e11c505b4b18a8d977d2490017cf87a9d06ab42dc7f5
- Reports/pet-stars-20261220/dog-result.txt  fe0d298f5e38dce395623453b2a419d8c64aad26e8354ea454f1b5c4eb795a91
- Reports/pet-stars-20261220/cat-trace.txt  df1d3568f245d5e6ebed11faffcb0815d45715994b912317f9f959956f9567a2
- Reports/pet-stars-20261220/dog-trace.txt  0b94ea8399cdc339addd346587293e2ac85b6d3d8ceb7d9db91cfefac9b8989a
- Reports/pet-stars-20261220/checks.json  4bda82355aa72ff1ac1a4478c38bfc8851ae87689f67171b02f0fc358b378ada
