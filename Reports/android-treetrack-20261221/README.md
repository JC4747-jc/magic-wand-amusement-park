# 树木跟踪 Android 验证包

2026-12-21 16:51 +08，源 mr/jc 9ce99531ae5391dc5e6361406562e0a19cbc8ce8。相比[上一个包](../android-wisps-20261221/README.md)，1860 项输入只有 ParkController.cs 改变。另有 12 个编辑器测试文件在构建清单外。位置回放见[编辑器对照](../tree-transient-20261221/README.md)。

r2 预检通过，复核 XR 文件并还原。r6 单工生成 ARM64，native_check.py 核对 Observe 的跳变、首次暂存、二次确认与插值顺序，LoseObservation 和 Clear 清理暂存。r8 类型库生成。r14 仅将两处编辑器重复检查替换为预检日志 9917BCF00992 标记，运行时输入未换。打包后发现 ProjectSettings.asset 自动改变，已按原哈希恢复并验证隔离工程 1840 文件。r14 采样最低可用内存 4.396 GiB，最大磁盘增长 209 MiB。

本机 android-treetrack-20261221-r14/AllScenesValidation.apk，80281036 字节，com.yn.picmagicmr.validation，SHA256 f458ea6959c5c64104cfe416a106be41ec37ddfe4dba13b5ac9b555e5987d499。通过 v2 签名、对齐、CRC 和 474 个导出文件核对。15 场景由 BridgeStereoFusion 首发，极光湖纹理与树叶着色程序保持，16 个原生库中只有 libil2cpp.so 的 CRC 改变，Build ID afad1c753e8af76e460b7fd04c1301d2e47e70fc 与 r6 匹配。新包全局元数据包含 pendingTreePoints。

本次提交仅含构建与核验记录、脚本，APK 留在本机。ADB 未列设备。静态检查不覆盖实际头显、生产树权重、真实手势或最终画面。

## SHA256

- Reports/android-treetrack-20261221/acceptance.json  50c621d3f0a891a70e2c4b992d1d8fb65f50625c743a66b3b3bd27bc97931697
- Reports/android-treetrack-20261221/AllScenesValidationBuild.cs.stage  3a31c49dca5a662f45cc018d67f0e39e747a4381948e99c0ba437afae336b307
- Reports/android-treetrack-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-treetrack-20261221/candidate-input.json  51dcaf310e7143dfd8233665f8e30ddd0a935f8ad694361f30b1b550bcbd8998
- Reports/android-treetrack-20261221/check_preflight.py  aa6940344b7ef4e018245e44c655484a729e0e667fed273982e65eff0dbcf8aa
- Reports/android-treetrack-20261221/database.ps1  af2e0f0f02fbb92ddc1d156091cdeba268f9a762b203cfc46b7466beb2251885
- Reports/android-treetrack-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-treetrack-20261221/native.json  c8629a5fa56fc4e78a02b4da8f371e59a65f05ba4bee3745ca3905ede7fcef44
- Reports/android-treetrack-20261221/native_check.py  c7a3b14387b3a6c7cdff311733bd1e8917a88d2f0aab84520f1cd0467fbb8c56
- Reports/android-treetrack-20261221/preflight.json  6fa807d4fc372cdd94f0c1877e46a6ab8245839221139212e7fb4fc7ed831069
- Reports/android-treetrack-20261221/repack.ps1  56323fca94064fd8d062941cdcc27a6075857079d133a3603705d9ebfb4b1062
- Reports/android-treetrack-20261221/ResourceBoundedAndroidBuild.cs.stage  24d790b0aaf6c2e9b478581228e9b184bbc950a829cbff496bc5d7e379711746
- Reports/android-treetrack-20261221/restore.ps1  dfcf16ca270e84ef1d6732a8061455b5dea3e800a873b08846c57f556f8559f2
- Reports/android-treetrack-20261221/run.ps1  0469a4b9116c6100a05f5b7e576c7a2701f8259ec2208612c218e2c81100309a
- Reports/android-treetrack-20261221/split.ps1  fcd043a944a6294df8a58d0f239b2af7fbae5260b7b7a9e684965b05f2305b9e
- Reports/android-treetrack-20261221/variants.py  de833a2fa13464f6e6ed59f4ca9a8af929090af5f7d563e5eb2587d33726e2e5
- Reports/android-treetrack-20261221/verify.py  a95e0c115598f34c1dedf89ff917181c8dc85a0310a9543b4c9cf092d99326bd
- Reports/android-treetrack-20261221/verify_inputs.py  b03bafd620012cd5e6f03fe1ea9c5e8f3f7fb6bae5700f0e3d94341e26b3a47a
