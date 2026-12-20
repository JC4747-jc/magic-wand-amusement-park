# 最新 Android 候选对应的桌面实时识别联调

来源 e5d049e844c8a229f0ae82fe8c7ac98722d8cb19。对照 [Android 候选](../android-rain-20261221/README.md) 9d577eb9，APK e1c260cd60c5f0712265061b1d51112926b931850a8b9af24c76b13537ca940e。两次各核对 1858 项原始输入、6 个编辑器测试文件、服务代码和权重，另核对 1840 项还原。Android 打包的两处临时 Editor 预检调整未用于本次 Unity 测试。服务在本机 CPU 实时推理，Unity 经 BridgeStereoFusion 和原有 JPEG、TCP、双目定位链路进入场景。每条线路重复一张公开校准图，合成头位姿和手势，不能据此测泛化、现场追踪、PICO 性能或安装结果。

- [出租屋六帧](room.png) · [日志](room-trace.txt)。73 条有效回包，椅子 ID 稳定。A 风格、B 湖窗、C 水母、D 天花板糖果雨共存。中断后清空效果及标定，三次确认后恢复同一实例，未重新标墙时 B 被拒，A 能再次施放。已看掌心、释放、墙面及主视图，黑底代表透明区。
- [植物十二帧](plant.png) · [日志](plant-trace.txt)。174 条有效回包，左右盆栽 ID 各自稳定且不同，选择右盆。默认和点云花各完成 A/B/C/D，2048 粒子重新聚合。断流重获后 B 重新触发语音事件。已看双盆、散开、聚合和近景。主视图文字在缩略图中偏小。
- 出租屋首次在服务预热后可用内存低于 Unity 启动线，未启动 Unity。改为有界 Unity 先启动、加载期间启动服务。room-r2、plant-r1 的最低可用内存采样分别 3.728、4.029 GiB，服务已退出。路由测试各 5 项通过。日志中模拟手部最大采样间隔约 150 和 296 毫秒，需后续区分截图开销和运行时延迟。测试依赖本机缓存和原始回包，保留运行号以免覆盖证据。

## SHA256

- Reports/rain-live-20261221/run.ps1  8d96ef146cabc14a9d16030b0e682eb678ff4e3dc42d9b76d2df53d22abd1b23
- Reports/rain-live-20261221/live.py  e94afe7c86aee851a4dbda8ff557af39b6dcfb8f0d37c77df1226556bfafc1e0
- Reports/rain-live-20261221/verify.py  0ef854ac69a531206ff9a63942d88c3ed69056f9e53641c859b62f3eaa586ddc
- Reports/rain-live-20261221/room.png  3518a9a6a5f0a6712d54fe010c0e80f581354b7c1f717ef7e30a884c005c31c0
- Reports/rain-live-20261221/room-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/rain-live-20261221/room-trace.txt  43d0de2d69901fa8fbb7c0d51cf0596d570f45eacc2348d191fdf1a7b6169864
- Reports/rain-live-20261221/room-checks.json  24ce471cc18d4114bea4d9ca3ce1e828c861ae3afb1adac4f250869a801c2f7e
- Reports/rain-live-20261221/plant.png  4bd18510fe9c00ece09f497b90a057385aed00c213eedb2734facc9b1d3d4061
- Reports/rain-live-20261221/plant-result.txt  918c35797194ddcd26c2f8ea97c831c9dc7a979a8f11402939e8bf65657f7285
- Reports/rain-live-20261221/plant-trace.txt  65dbb9919de8a7af719c5f486bf519be93ccb78286e95b2f8ea245cff1ec23ab
- Reports/rain-live-20261221/plant-checks.json  fd9e3797f92f79758f41ea97f953518a653f219cd1dd804220be9ffb730af722
