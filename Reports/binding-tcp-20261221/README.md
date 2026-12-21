# ParkTree 编辑器双目帧与 TCP 回包验证

2026-12-21，源 mr/jc ae6857ed3fe013acb402134e7eacc8c30a99c4b5。使用 android-fronds-20261221/candidate-input.json 的 1860 个输入，仅替换 ParkStereoReceiver.cs，另暂存两份测试文件。Unity 6000.0.33f1 编辑模式打开已保存的 ParkTree 场景。r1 暂存目录与有界启动器同名，启动前退出。分离目录后 r2 收发通过，但首帧完成模型创建后的日志为 305.8 ms，不能代表空间门控时刻。r3 将 capture_to_reply_ms 改为解析后门控时帧龄，capture_to_observe_ms 单列完成观测时的帧龄，增加实际落点校验。

## 边界

- 由测试手动调用 Awake、OnEnable 和网络 Update，向原 TCP 组件注入已建立的本机连接。保留真实 AcceptPair、姿态插值、JPEG 编码、PICF v2 写入、网络读回、JSON 解析、深度计算和控制器观测。测试手动重置发送限频计时，未测试连接握手、自动重连或帧率。
- 固定随机灰度双目、32 像素视差、512 像素焦距、0.0625 米基线、单位姿态和合成树框。以发送成功回调中的同步等待模拟发送路径阻塞。未跑 PC YOLO、真实相机、Bridge 菜单跳转、Android 或 PICO。不能作为实机距离精度或帧率。
- 每帧先尝试替换待处理图对，断言两眼引用及发送帧号未变。再依次发送时间戳减一、零、加一、旧帧号、正确回复和重复回复。前三种时间戳及旧帧不消费等待。5 帧 30 条消息共触发 4 次识别，3 次完成定位。额外延迟 360 ms 时仅识别，1560 ms 时拒绝，调用 Update 后超时并在下一帧恢复。两个延迟请求未生成独立的 late 锚点。
- r3 三次正常回复在 26.3、19.3、18.1 ms 通过，完成观测为 134.6、24.7、23.8 ms。锚点约 (0,0,-1.0005) 米。测试人工预设了约 10 ms 的起始帧龄。日志中 gateAge=-1 表示未接受。采样最低可用内存 5.36 GiB，进程树采样最大 1520 MiB。已核对 1862 个输入及 69 项临时改动恢复。

## 复核

在本地已有 D 盘隔离项目、缓存与原始候选输入的环境中，从仓库根目录执行 pwsh -File Reports/binding-tcp-20261221/run.ps1 -Tag 新编号 -Run（编号使用小写字母和数字），再用 Python 执行同目录 verify.py 并传入该编号。bounded.ps1 派生自源提交 Tools/run_room_magic_review_bounded.ps1，指定本测试入口及目录，保留资源和进程保护。原始日志与暂存备份留在本机，关键轨迹与哈希见 evidence.json。

## SHA256

- Assets/Scripts/Perception/ParkStereoReceiver.cs  7823727570e64f7ac827fefbdf3fb17e13cf3a0462e4177ab4ddde7cbc9282e7
- Reports/binding-tcp-20261221/run.ps1  3aa2ae9f7351488bc553b6ca9e2c893534578ef4db1aec70dc07098b6279c467
- Reports/binding-tcp-20261221/bounded.ps1  e07aabf1bb4b90c289f9e327f30f8ec692d9479cccb734df7eb3f1a43b298ee3
- Reports/binding-tcp-20261221/FrameBindingProbe.cs.txt  1dafbb06a9e9132bb33fc72acb7fc96dc4ca8469a5bba67ca022c066aa134981
- Reports/binding-tcp-20261221/FrameBindingProbe.cs.meta.txt  ea026c1133f8b783c0ef042eda76259f39902d6ca5138520cf7eef3f7897efb4
- Reports/binding-tcp-20261221/verify.py  6827d4950b9889c25a01ee493bee38bc28750a4e23696108b8b0c1b10ffd9850
- Reports/binding-tcp-20261221/evidence.json  1f7aa725cdb9303659472b6794888a915fbfef0f6a3f27aa27cbb311d487962c
