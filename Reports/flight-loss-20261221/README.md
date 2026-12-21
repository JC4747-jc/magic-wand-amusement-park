# 湖景 B 飞行中断与重新标墙

2026-12-21，源 d4d0556fab2b47ec6dfb527d92a7588b9ea94582。生产代码未改。Unity BridgeStereoFusion 进入出租屋，固定教室照片、双目样本、模拟头姿和手势，经实际 PICF、TCP 和 CPU YOLO 收到 72 条连续回复，目标 ID 一致。r3 采样最低可用内存 3.651 GiB。

![首次释放、失追后、重新释放、湖景展开](room-r3.png)

已查看主相机四帧。首次释放截图取自模拟相机更新后，稍后的失追调用发生在动画 1.319 秒，仍有 1536 颗粒子。测试调用实际接收器的 InvalidateTracking，检查粒子清零、手势释放、墙面及天花板失效。旧回复仅用于分类，三次新定位后恢复同一实例。未标墙的 B 被拒绝。重新确认天花板和墙面，两次墙角捏合将中心向右移动 0.5400 米。重新画圈只触发一次 B，1.194 秒有 1536 颗粒子。最后检查湖景在新墙面展开，旧配色未恢复，飞行粒子归零。黑色为透视区，保留调试界面。未验证硬件失追事件、动态摄像头、真实手势或 PICO 渲染。

r1 编辑器完成但结果字符串缺少启动器场景前缀，未计通过。r2 通过自动检查，网络回调中取首图错过模拟相机姿态。r3 更换首图采样时机后复测。隔离工程恢复 1840 项，核对 1858 项生产输入、6 项测试输入和 147 项样本文件。prepare.py 从父提交生成隔离测试脚本，仓库根目录用现有本机环境运行该脚本，再用生成的 live.py room r3 和 verify.py room r3。重跑请在新目录使用未占用的运行标签，保留原证据。

## SHA256

- Reports/flight-loss-20261221/prepare.py  37be267a84d36fbfe812841935ca15001159024129bf4e4029b2dbfceb81e8d6
- Reports/flight-loss-20261221/evidence.json  dd46aff56f53051dc8a699473ec7f7b21cd77584dca7515361f7ce72564a2d25
- Reports/flight-loss-20261221/loss-active.png  352cd4284a98083cc7bb863812bdaafa5b403972ebfea780e885eed710dae853
- Reports/flight-loss-20261221/loss-cleared.png  1673052d7643401a3fca1bdb7bf6bff79495c3d1fd15f5d7ab8662575c080482
- Reports/flight-loss-20261221/new-release.png  fbcf62dea492f46f7fe3fbbbc990d116cb6e79585df1e82a4f9745d47bd937ad
- Reports/flight-loss-20261221/loss-recast.png  3f34213607ddcb013ba92d10f59a8940ec08addb2f7e993d9aee9bb57faa673e
- Reports/flight-loss-20261221/room-r3.png  574a6f35053109ff402a4a352b62bdd0f7f4bf180fbe51c3d04ae57de8bb6b91
- Reports/flight-loss-20261221/result.txt  ffbd45a9f15f007a137a9ec564ed647d85d341fba66b1ef59e20475a5f29e5bb
- Reports/flight-loss-20261221/trace.txt  23fdd13f73b8373ae9314c2bcb26710ff94743121210394a6d01baebf04b6615
