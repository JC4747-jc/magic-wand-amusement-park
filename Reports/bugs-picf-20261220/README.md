# 蟑螂和蜘蛛的 PICF v2 检测与失跟

2026-12-20 03:00 +08。以 mr/jc fd009bad83844d12d7665e14e17d637067015ca4 的 object-detection-demo 为准，逐文件比对本机服务。使用既有 D 盘环境从仓库根执行 python Reports/bugs-picf-20261220/probe.py 和同目录 score.py。只在隔离副本写入候选路径，127.0.0.1 单服务 CPU 推理。结果含输入、日志 SHA256 与资源采样，最低采样可用内存 6.295 GiB。未上传照片或权重。

原配置 bugs.weights 为空，首帧实收 SCENE_NOT_CONFIGURED。其余 30 帧只指定 [开发候选](../bugs-win-source-20261219-r1/README.md) 005097ff9bbf0657600b7f936a879d851b6fb9c7145e95c005d2f7f619dc8bbe，实收 UNVALIDATED。DiscoverySelection 对该标记的虫类自动路由关闭。未改策略。

16 张开发验证图按同类、置信度降序、IoU ≥ 0.5 一对一计分。蟑螂命中 8、误检 1、漏检 0。蜘蛛命中 6、误检 2、漏检 1。已查看衣鱼状负例 710617067，同帧误报两类。767115733 额外蜘蛛框，63872375 漏蜘蛛。该组用于选权，不能用于独立验收。

首轮因负例出现两个误报而无法用作无框输入。改用房间照片 115691381，第二轮误用通用跟踪器 0.6 秒阈值，0.85 秒仍保留 ID。核实 scene_router.py 专用阈值为 1.5 秒。第三轮首次内存不足未启动，Unity 退出且资源恢复后执行。31 次回包中，蟑螂和蜘蛛分别间隔 0.922 和 0.906 秒返回沿用原 ID，间隔 1.891 秒均产生新 ID，时间按客户端收到回包计。另用实测框在受控时钟重放两类各五个间隔，1.5 秒边界仍保留。

仅桌面客户端发真实照片到原 TCP 服务。未实测 Unity 选中、双目定位、手势、Android 或 PICO。ParkController 默认 0.65 秒失跟，须另验跨过该时长后的重新确认与动画复位。

## SHA256

- Reports/bugs-picf-20261220/probe.py  9d7749406575f403658898f7504bb0e0622e9a8545bedf8fadc322c4135386d7
- Reports/bugs-picf-20261220/score.py  6958abd2648430670889c8f3fc4377c1beaf4d63c6cd7920644fad73ce3df116
- Reports/bugs-picf-20261220/results-r3.json  74e6507dd6dab6969283e62fa59f5aeacc782a74c0c4ff5b3b8f28abb4bfed87
