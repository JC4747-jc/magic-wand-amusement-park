# 出租屋双目与实时 YOLO 时间戳回归

2026-12-21，源 4d99d8aef493719c6c7cb3879385d5b6083df805。[Android 双目包](../android-binding-20261221/README.md)的 1860 个原始输入加两份临时 Editor 文件。使用[此前房间联调](../room-live-20261220/README.md)的公开 Playroom 同一彩色帧、左右灰度和标定。未读取盲审图片。Unity 6000.0.33f1 编辑模式打开 ParkRoom，使用原 AcceptPair、JPEG 编码、PICF v2、TCP Update、JSON 接收、双目定位与控制器确认。本机 CPU tcp_server.py 实时调用 yolov8n.pt，房间路由返回 chair，模型标记 PUBLIC_BASELINE_ONLY_PICO_PENDING。保存了 18 条实测输出的帧号、时间戳、框、置信度、跟踪状态及锚点。

## 结果

- 五项服务路由单测通过。r3 的 18 条回复均与发送帧号、毫秒时间戳及权重哈希匹配。15 次进入定位。首帧 320.3 ms 仅识别，正常预热后未额外等待的 15 帧中位帧龄 144.9 ms，范围 121.3–295.2 ms。帧龄含模拟曝光起点的约 10 ms，不代表模型耗时。第 4 帧确认跟踪，模拟姿态下落点约 (0.59334, -0.36153, 2.61555) 米，无独立实测坐标真值。
- 第 11 帧发送成功后同步等待 360 ms，识别有效但撤销位置。原实例在第 14 帧重新确认。第 15 帧等待 1900 ms，拒绝过期回复。服务跟踪编号超过 1.5 秒期限后更新，第 16、17 帧仍待确认，第 18 帧才允许新实例跟踪。原实例保持失效。
- r1 头两帧 380.8、476.0 ms，第二帧即要求定位导致测试终止。r2 增加启动样本后通过短中断，长中断仍要求编号不变而失败。核查 scene_router.py 与实测编号后 r3 显式检查编号变更和重获，不更改生产时限。最低可用内存采样 4.50 GiB，1840 个隔离工程文件恢复。

## 验证边界与复核

重复静态样本，未衡量泛化准确率。头姿、外参旋转和发送阻塞由测试设置，编辑模式手动驱动生命周期和网络轮询，注入已连接的回环套接字并重置发送限频计时。未验证自动重连、动态环境、PICO 采集或真实手势。没有改生产代码或 APK。

在已有本机隔离缓存、源图和工具链下，使用训练环境 Python 在项目根目录运行本目录 live.py r4（换用未占用编号），再执行 verify.py r4。r3 原始日志和回复保留本地，摘要见 evidence.json。

## SHA256

- Reports/room-binding-20261221/run.ps1  7bb01233a76ac1bea90805c1fcaa91bee53d6cb9ed63c28e308ea63577143426
- Reports/room-binding-20261221/live.py  8b24b3edd6bd4db18523fc9cce66e4f28c3124c7f6849d52507fd9823c8ad617
- Reports/room-binding-20261221/bounded.ps1  832f0d0f5cd5d32c1c0ea4af59229db146c08d5c2f2c7fc490d3b3247ca62110
- Reports/room-binding-20261221/RoomBindingProbe.cs.txt  0f53f593c55e976ab4e8e9227ab000bb00dab80b96f0ea1a233829088fd2433c
- Reports/room-binding-20261221/RoomBindingProbe.cs.meta.txt  af5e54218c51cd7f5d433cca5313b2ac078b242b2cf5ba24136c68cf64a6821c
- Reports/room-binding-20261221/verify.py  837f874d64100e0792f3bc60d530384a481fba275db8cc22535bcd1e3827ee8d
- Reports/room-binding-20261221/evidence.json  69c61c56a66c515791442f40be0fca55f24178b381491650adf633060177b27c
