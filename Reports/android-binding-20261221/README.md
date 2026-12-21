# Android 双目帧绑定验证包

2026-12-21，来源 3c79797de6679b414ffc2e9450f74a5325d4b8d6。对照[柳树验证包](../android-fronds-20261221/README.md)，1860 个输入只有 ParkStereoReceiver.cs 变化，含 [时间戳与帧龄修复](../frame-binding-20261221/README.md)及[回包和观测耗时拆分](../binding-tcp-20261221/README.md)。额外 12 个编辑器测试文件不在构建清单。

Unity 6000.0.33f1，Android SDK 来自 6000.0.26f1。r2 完整预检后生成依赖图，r5 单工 ARM64，r8 类型库。r14 临时替换两个 Editor 文件的重复预检调用，记录已通过的 r2 日志哈希前缀 569FA5B4E2A0。运行时代码未替换。隔离工程 1840 项恢复。r14 最低可用内存采样 3.926 GiB，磁盘增长最大采样 151 MiB。

本机 android-binding-20261221-r14/AllScenesValidation.apk，包名 com.yn.picmagicmr.validation，80279420 字节，SHA256 89286a2c61d5dd58862503024ac65e0943fd12c05638b23ba02290c45ef6c284。检查 v2 签名、对齐、CRC、474 个导出文件及全部 15 个场景。与前包比较，15 个 level 文件逐字节相同，极光贴图及湖景、树叶着色程序相同。16 个原生库中仅 libil2cpp.so 改变，Build ID aea61dfee01c1daea59dd8169d6e9c5ee0345f92 与 r5 一致。生成代码确认上传前取时、成功发送后绑定时间戳，回包时间戳不符在消费等待前返回。新包元数据含 expectedTimestampMs。

复核入口为 verify_inputs.py、check_preflight.py、native_check.py 和 verify.py android-binding-20261221-r14，需保留本机分阶段缓存、前包和工具链。仅上传报告、清单和复核脚本。ADB 当前没有设备，未安装、未验 PICO 真机或现场 YOLO。

## SHA256

- Reports/android-binding-20261221/acceptance.json  a1fbc24a9dc27608c1a0b29cb231c513858be137168b9e6adb3df963656b306d
- Reports/android-binding-20261221/preflight.json  487a7e0f4e0eed49ffbda9119614abb6a599102175deb91b7a631e3fca890322
- Reports/android-binding-20261221/candidate-input.json  37552c4e1335539c085594bf2ba83af957d4f80740db7eed520dcd722f04c829
- Reports/android-binding-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-binding-20261221/native.json  1d025a6c441a1213ccbcdaab1eda85c1a98013ad89607e3f0e1c0933554710c8
- Reports/android-binding-20261221/verify_inputs.py  b03bafd620012cd5e6f03fe1ea9c5e8f3f7fb6bae5700f0e3d94341e26b3a47a
- Reports/android-binding-20261221/verify.py  cb53cefd3883a5e9685bc6f5b6c77398fa4fd8059a8e73df2e67da06f639815d
- Reports/android-binding-20261221/variants.py  de833a2fa13464f6e6ed59f4ca9a8af929090af5f7d563e5eb2587d33726e2e5
- Reports/android-binding-20261221/check_preflight.py  aa6940344b7ef4e018245e44c655484a729e0e667fed273982e65eff0dbcf8aa
- Reports/android-binding-20261221/native_check.py  5f07d3b853be857bee0e89e032135b8b698845274fa7201146309903bb28ce80
- Reports/android-binding-20261221/run.ps1  62f4003d2511f449004b0a88a245c64012ed761df357388d491816b32e70f888
- Reports/android-binding-20261221/restore.ps1  370eb1380f74f7ed701e1f747862e14450b02d510ae43895832f15c2df16bd56
- Reports/android-binding-20261221/split.ps1  0d26b8c7a94e8df0109541f417e6b4621dea3dc9f385c2be65c900202f61d46b
- Reports/android-binding-20261221/database.ps1  01cbfe6238baab433f93f48cfd7429ac035d22559385dc35d0774ee9c3c8a9ba
- Reports/android-binding-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-binding-20261221/repack.ps1  49f46358271264ba0fcc57bb078d58ca45a3787b3d3922a43d459aa27e29e6e5
- Reports/android-binding-20261221/AllScenesValidationBuild.cs.stage  3fa290eda6e727465727b3ad5013a09c4c8a6328770765c3ae4324f25ff587b4
- Reports/android-binding-20261221/ResourceBoundedAndroidBuild.cs.stage  e614f889426f81f82365baf42a3c612c2b15930ae17c65328685595526aceacd
- Reports/android-binding-20261221/android-binding-20261221-r14/apk-source-assets.json  a93de48cec034650e996b06f398b802db1c445bd49abf32a70f91a14e5b26f93
- Reports/android-binding-20261221/android-binding-20261221-r14/apk-structure.json  09f4708091a1cce7d731f55695cdb02a9e7a3713bec168d8d84129681dccfb6b
