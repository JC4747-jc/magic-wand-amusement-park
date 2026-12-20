# 像素虫六拍收尾与主入口回放

2026-12-21，基于 0adb08004626c714aaadb32949078ad0083f2263。生产只改 ParkActor 舞步索引，进度到 1 时原公式得到索引 6，多一次向右偏移。现在第六拍保持左移直到归中。自然、像素两种外观各测蟑螂和蜘蛛，完整采样去重后均为 0、+4、−4、+4、−4、+4、−4、0 厘米，锚点采样偏移为零。另测腿部 IK、撤销、中断复位。steps.png 为实际渲染，列为起始、右、左、归中。

隔离 Editor 从保存的 BridgeStereoFusion 手动点击 Bugs，禁用硬件轮询，向原 ParkStereoReceiver.Receive 重放 bugs-picf-20261220/results-r3.json 第 17、12 帧检测。保留候选的类别、框、实例、置信度和 UNVALIDATED。每种重复一张开发图，重建帧号与时间，单目灰度平移 40 像素模拟右眼，使用模拟头姿、手势与手动拟合。两次定位未选中，第三次定位后指向捏合选择。e、f 两轮各测两种虫，A 像素化、B 画圈跳舞、C 横挥旋转约 720 度、D 握拳张开产生 16 金币和 8 碎片，重复 D 拒绝，撤销恢复。preview.png 按此顺序，专用固定相机。已查看两张拼图。

复现使用原本地数据和隔离工程，make.py 从父提交输入生成测试快照与脚本，PowerShell 7 依次运行 run.ps1 和 dance.ps1，传入 -Checkout 基线检出目录、-Run 和独立 -Tag。verify.py 依赖本机 e、f、dance 日志及上轮 RoomMagic-v5 输入。首次需匹配的源检出及 PowerShell 7。b 修复测试接收器类型，c 初始化选中时的朝向基准，d 发现 B 唤醒后仍有呼吸侧倾，改为核对 C 前向复位和总倾角不超过 1.81 度。三次成功运行最低可用内存采样 4.18 GiB。

默认虫类权重仍未配置，自动发现继续拒绝未验模型。没有验证在线推理、连续视频、实测双目、真手、PICO 或更新 APK。未上传照片及权重。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  14b549314ff68839127298af4418e3db08ccf2657834ce6cb9f8e6cdb19ce1a4
- Reports/bug-replay-20261221/make.py  33942490b9bea8e847feea942b15eb9c712b39a9065e812df025bde3fc2599e4
- Reports/bug-replay-20261221/Replay.cs.txt  ce08e2af733c73606fca437777eecab3129d623c4cfd929ebacc40b827957588
- Reports/bug-replay-20261221/run.ps1  b7275fe31a23f59fae6d394a560129447d6cb868de2b25f52c5113b164cdaef9
- Reports/bug-replay-20261221/dance.ps1  7be35230b9f05653f7a641aaafbd4506e8e07b6baeb8883bb1be6faefbe39d70
- Reports/bug-replay-20261221/verify.py  c453ad22845bfc972b3ce3273b8cbfa61d91ebe2744f7179fd164446c0af0bfe
- Reports/bug-replay-20261221/steps.png  691d565cdc1a27b2dc4e6e5a15e1a6812d3ab2ff227070f096e49177e639abe3
- Reports/bug-replay-20261221/preview.png  ed3ab4037d862ecf0d710523e4c655f730c7c58f34ba379b701af012402d6ccf
- Reports/bug-replay-20261221/evidence.json  d4c809166aec980119242428e1ebedeac7eb1210646f92553450b4e86a981034
