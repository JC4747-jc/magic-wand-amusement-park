# 透视水彩与乐园手势 Android 测试包

2026-12-21，来源 mr/jc 1da9891a793685c76f4c418da674eb5e5395f4ec。与 android-touch-20261221 对比，1858 项输入中更新了 TabletopGestureRules.cs、RoomMagicVisual.cs 和 RoomPassthroughStyle.shader。固定图 CPU YOLO 的[桌面验证](../room-pigment-live-20261221/README.md)单独记录。本地 APK 位于 android-pigment-20261221-r14/AllScenesValidation.apk，80,008,504 字节，SHA256 edd90e4174ec74f5f625a6bf7120535bdaceda6329d251082a115e8f11b38670。

r1 完成 14 个必需场景在内的 15 场景、自然模型、透视房间、共享交互、双目和 F2G 预检。生成类型库时遇到托管内存异常。还原 XR 临时移动及项目设置后，核对 1840 项隔离工程输入。r4 单线程编译原生代码，内存恢复后 r8 独立生成类型库。r14 在同一输入上复用 r1 预检，仅切换两个编辑器构建入口的预检调用，最终构建成功，日志无内存异常及着色器错误。四阶段最低可用内存采样为 3.139、4.384、5.565、3.336 GiB，最终构建磁盘增长最大采样 152 MiB。已还原隔离工程。

verify.py android-pigment-20261221-r14 依赖本机中间产物及旧包。核对 BridgeStereoFusion 为首场景、474 项导出文件、3881 项资源来源中的 42 项必需项、签名 v2、CRC 和对齐。15 项打包资源对照中仅透视水彩着色器改变。检查生成的 IL2CPP 水彩朝向、捏合与画圈规则，包内 ARM64 库 Build ID 与独立编译产物一致。两次 ADB 查询均无设备，未安装，未验收 PICO 实机透视、手势与性能。

## SHA256

- Reports/android-pigment-20261221/acceptance.json  59baba69b7da90a1eca282b6b0f8653623ff90eca37769805c7f6855afccc93a
- Reports/android-pigment-20261221/AllScenesValidationBuild.cs.stage  5a6b7427438bd123d37717748025e2fa23c385bc86edb04115e20c972c60063a
- Reports/android-pigment-20261221/before.json  3ef2f6a34354789a27885d2933a3a197f8728714ea2d36c0a5c450e1e5c0c893
- Reports/android-pigment-20261221/candidate-input.json  3fd939a58bb80b8cf0e289120a28cbebc0f85755c190fea8b305b11bd70be9b3
- Reports/android-pigment-20261221/check_preflight.py  3a0b4c8c702c5d92b4e91f5b01fe1a08dcd7add8129e67a406c8426a28c47b67
- Reports/android-pigment-20261221/database.ps1  71e950c783ff48ab17e6605574f3d3ade9fb4a2ca70fd45fd9d20d3118f056c4
- Reports/android-pigment-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-pigment-20261221/preflight.json  b31b2bd63adcea8bd89acf8be72ad6d2e1550b8f792e830221ddc96551f77aec
- Reports/android-pigment-20261221/repack.ps1  96c26dadb8a97f37c85fb6d243165ea280acda02dc68244a7fa6439dc9ac790e
- Reports/android-pigment-20261221/ResourceBoundedAndroidBuild.cs.stage  bb93eccde49230e69e4c3241b27da7a583cae26912542c7672efb79663038d78
- Reports/android-pigment-20261221/restore.ps1  360938ba39614533718c8f0b35d4a89649cb2727cdd699729799dfc95cf90d98
- Reports/android-pigment-20261221/run.ps1  cc7ec635cc1387acdd7975b797d6583d9ee2962e991b16f18a8b51e908b1fec8
- Reports/android-pigment-20261221/split.ps1  2121d05891256cc90ff53256c420ad54a8e5713806331df53ab45c97f06283d1
- Reports/android-pigment-20261221/verify.py  7e306405a3ae80bfd42bd25a326e8a0826c8398c0bd68ca575c5be17701d27b2
- Reports/android-pigment-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
