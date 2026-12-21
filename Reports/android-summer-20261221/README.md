# 夏风和出租屋粒子 Android 检查

2026-12-21，来源 mr/jc 9e6285c683881e5f1de62aaf2b03bb94321ec7da。见[夏风](../bridge-motion-20261221/README.md)、[预览](../room-scrub-20261221/README.md)及[连续输入](../room-continuity-20261221/README.md)。相对上次包，运行时代码变化为 ParkActor 和 RoomPhotoTransfer。新增 RoomSpellPreview 及 meta 仅用于编辑器。

隔离目录核对 1860 项输入，r2 执行六项预检及代码生成，r5 单工编译 ARM64，r8 生成 TypeDB。r14 复用预检结果，两个编辑器构建脚本的预检调用替换为日志，差异见 stage 文件及 verify.py。已恢复核对隔离目录 1840 项。原生编译采样最低可用内存 4.409 GiB，打包阶段 3.382 GiB。

本地 android-summer-20261221-r14/AllScenesValidation.apk 共 80024892 字节，SHA256 2b6408e563e31df07adc1ace7d3366037be4efda2bcd516acbf1f7fa7449c64d。签名、对齐、CRC、15 场景通过。核查生成 C++ 夏风和照片入口，包内 ARM64 Build ID b15a2fa430749cd5d7dca032ec407081c7618797 与编译输出一致。元数据包含 summerGust 和 BeginFrom，未检出 RoomSpellPreview 和 SamplePreview。ADB 未列出设备，未验 PICO 画面或手势。仅提交检查材料，APK、缓存和原始日志留本地。

## SHA256

- Reports/android-summer-20261221/acceptance.json  5a52948e9b1056418408addf0fb99e071069b6db94a866fabfe0b24dfe1f443a
- Reports/android-summer-20261221/preflight.json  68a4a8428991a2e3b5f50ac1119eee6b05d9b42d0ae8c35bd52cd9364747fcaf
- Reports/android-summer-20261221/candidate-input.json  71b7c235cbc01f969f1b85e8a7e8a2b6bc222aba3e5358699dc2a7757dac2b36
- Reports/android-summer-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-summer-20261221/native.json  7e434e09735b24fe2c3f8c0e6e567b22bedc53b902faec1fdd7b39001345720c
- Reports/android-summer-20261221/verify_inputs.py  b03bafd620012cd5e6f03fe1ea9c5e8f3f7fb6bae5700f0e3d94341e26b3a47a
- Reports/android-summer-20261221/verify.py  65a2f88dc151c8f25dc564854b86e8a8f57fc808f2ba559502d2b1c6b1b6a2d6
- Reports/android-summer-20261221/check_preflight.py  aa6940344b7ef4e018245e44c655484a729e0e667fed273982e65eff0dbcf8aa
- Reports/android-summer-20261221/native_check.py  24f6c25bccca5ffeab80a2eef61e2cde07d9d7bc47791a93fc426af465899a6e
- Reports/android-summer-20261221/run.ps1  82b4b36190594813304dfee8274c0d9c93667dc54be352ab66fd7e0f454d30a0
- Reports/android-summer-20261221/restore.ps1  2d166c3c41e0023d64bb0bc63c192fc0a2cad19cc3d2ecaa8f66bef754377b4c
- Reports/android-summer-20261221/split.ps1  51ef9fc39e5ca79427e3736f46cc46d05cd21d021ac024281ed8ad8181ce1910
- Reports/android-summer-20261221/database.ps1  bf06ff1ba894446a31bb2314bd6f7ba895f51240f5f26a663de23d572fd7e829
- Reports/android-summer-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-summer-20261221/repack.ps1  b344a2204f7ee6a2c82982b5950087440c847bfe764e9d327f66631ad96f2de4
- Reports/android-summer-20261221/AllScenesValidationBuild.cs.stage  da25e4d1e756fa3d5a4dc1402118c07e4e1653b85c521ee1b59f5e77ebdd826a
- Reports/android-summer-20261221/ResourceBoundedAndroidBuild.cs.stage  47dcec7a42aba2e98d9b795efd9d6f13041db43d805e3f9d36165d25dfba7cd8
- Reports/android-summer-20261221/android-summer-20261221-r14/apk-source-assets.json  8db0c8d47d84fd5a72111f4f3e9263bd0edcf0e1d6b3fe4a43723c87dcb5ec46
- Reports/android-summer-20261221/android-summer-20261221-r14/apk-structure.json  d6a73222efae5e5f4e0db9cdcf5fe2d2373651747b7ef8357fb4645fdb9d8483
