# 透视出租屋与全场景 Android 验证包
2026-12-19，来源 mr/jc 557f2fe5766b43ef50217a448427e987a9739cef。Unity 6000.0.33f1。包名 com.yn.picmagicmr.validation。本地 android-style-20261219-r3/AllScenesValidation.apk 共 79,984,072 字节，SHA256 8302b3b9416585e4d6fae93724c578cad2f2287e763a5287022b6c77b8e82d31。未安装，ADB 无设备，PICO 双眼透视、现场识别、实时手势和帧率待验。

- 在仓库根目录运行 python Reports/android-style-20261219/verify_inputs.py 557f2fe5766b43ef50217a448427e987a9739cef 核对 1858 个 Git 输入。12 项编辑器验证文件排除。较 c27a37f5 变化 13 项。
- r1 同时运行编辑器与原生编译时采样剩余 2.87 GiB，保护中止。隔离测试生成文件并恢复 XR 和项目设置。r2 分离原生编译，最低采样 3.581 GiB。缓存导致 BuildReport 缺明细，保留旧包但不验收。r3 保留旧 PlayerDataCache 后重建，单并发，最低采样 3.68 GiB，磁盘增长采样最高 157 MiB。还原原工程 1840 项，逐项核对摘要。
- 签名、CRC、zipalign、15 场景顺序、16 个 ARM64 库、构建资源清单、14 项 GUID 及 IL2CPP 元数据检查通过。BridgeStereoFusion 首位。相对上版 f4f94d7e，SwanLakeWindow、RoomPassthroughStyle、PhotoCard、PetOutline 包内摘要变化。保留天鹅湖和水母资源。动画画面另见 [Unity 编辑器回放](../room-style-20261219/README.md)。
- 本地复查命令为 python Reports/android-style-20261219/verify.py android-style-20261219-r3。需同机 SDK、临时工程、前后两版 APK、before.json、分阶段运行目录及原始日志。构建脚本与失败记录留本机同目录。

## SHA256

- Reports/android-style-20261219/candidate-input.json  c90a80240fcb05a62d284bbd4e473204ddf5b1149b77e397da2f9a441946340a
- Reports/android-style-20261219/verify_inputs.py  39d835b1f121226b9f2e86f62bbb67baf80ac373779ede6a9a9c785bc8a9d6a3
- Reports/android-style-20261219/verify.py  fb6e2e9934a3c58cc9f6148bae249bc9ec918fcbb33883a7926a4391e53f388b
- Reports/android-style-20261219/android-style-20261219-r3/apk-structure.json  c951208249c858b543d0914d14dd6f238b3bdffd29c714f78af2e1df5aa1d1f0
- Reports/android-style-20261219/android-style-20261219-r3/apk-source-assets.json  3269928bd34b9ac694e17ac92c705d417940ae53147a64b314a9ca775478400f
- Reports/android-style-20261219/acceptance.json  044402ea7b38532b9e441edb89ca514e17afa4aaa8e125fe978121facf14ffd9
