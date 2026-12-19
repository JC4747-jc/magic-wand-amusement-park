# 出租屋 · 实时 YOLO 桌面联调

2026-12-20 02:24 +08。来源 mr/jc 16e3ce3900f666f943ae7d360acce519ed5179c0。与 [Android 湖景验证包](../android-lake-20261220/README.md) 的 1858 个运行时输入一致，另有 6 个编辑器检查文件。通过 BridgeStereoFusion 的 Room 和 Confirm room 进入 ParkRoom，使用原 JPEG 发送器与 TCP 接收组件。重复使用公开 Playroom 左图与校准双目数据，头姿和手势模拟。检测在本机 CPU 上实时运行，未使用录制回包。未覆盖变化环境、真实手势、头显摄像头、设备帧率或 PICO。

[六张抽帧](views.png) 上排为掌心、释放、墙面，下排为待机、主相机及四效果近景。各图机位和比例不同，黑底为透明区域的显示。已查看拼图。

- 5 项路由测试通过。72 条回包含首帧预热，帧号连续、时间戳递增、权重匹配，每帧检测到同一把椅子。重复同帧不用于计算泛化准确率。
- 模拟 A 切换风格、B 湖窗、C 水母、D 天花板糖果雨均触发。停止刷新后四效果与标定清空，恢复 3 条确认回包后重获同一实例。B 需重新标墙，A 可重新施放。详见 [日志](trace.txt)。
- live.py 使用已有本机缓存 plant-main-live-20261218，核对服务与权重 Git 字节后运行。run.ps1 使用独立 Unity 工程。verify.py 依赖本机 r1、回包、日志及 Git，校验输入、画面文件、回包和恢复状态。最低采样可用 5.05 GiB，1840 项原工程文件恢复。服务已退出。

## SHA256

- Reports/room-live-20261220/live.py  0ce19db3b8f107dfdabe110dab409fba8687e3f7797d7fd01dbc0eedbba3136d
- Reports/room-live-20261220/run.ps1  5ec0e3d9e8b78db829deff3d753a70946a1aeb2defc416a83e9e3d8fe5c84387
- Reports/room-live-20261220/verify.py  e14f6c223a23cd663ef586943e39932718de7d6bb3f53aa927c587f057d2785a
- Reports/room-live-20261220/trace.txt  5ba6a85a43d53fc31194cc9ee579f8e2c5ba50865b69e469cbf446981f6dbb6b
- Reports/room-live-20261220/result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-live-20261220/views.png  a8c815eb99dbc2d6e220d9a866e52967308468e19f4b65c837466a4273753e15
- Reports/room-live-20261220/room-main.png  269e4805d14744e7b2b100f7ae1804c24f39b6a0e626a9f8f6afa36e70a05455
- Reports/room-live-20261220/recognized-room-effects.png  693548d572c87dda57ac353933245280e403175c03d5579b03c0745ef424fe3e
- Reports/room-live-20261220/checks.json  0468cf0e8ffb7767e93dd1e070f208086fbfa7e863851dc9a41467103a3ed265
