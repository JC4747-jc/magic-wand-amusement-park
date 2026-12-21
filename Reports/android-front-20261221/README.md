# Android 虫类近层选择及双目补测验证包

2026-12-21 20:08 +08。来源 9aa8a508a4bee6b5e0ea19c8caf1dd51b0f1a022。与 android-headhud-20261221 相比，1860 项 Git 输入仅 ParkController 和 ParkStereoReceiver 变化。12 项编辑器回放文件不参与构建。首次 android-bugdepth-20261221-r2 在手势安全检查发现前方目标被抢选，build.log 摘要 d0d45479e1d812889ec444d4cf76267ffd8aa11e5b8cbcff52b3d74ca408b9f3。修复见 [近层选择回放](../bugs-front-20261221/README.md)，保留原测试，配合[双目复核](../bugs-depth-20261221/README.md)。

run.ps1、split.ps1、database.ps1、repack.ps1 用同一隔离 Checkout 依次 -Build -Run。r2 原始预检含模型、共享交互、场景、双目、姿态、透视。r6 单工 ARM64 编译，native_check.py 核 27 个方法，包括 Point 的近层两遍查询和 Receive 的二次匹配及视差检查。r8 类型库通过。r14 仅两项 Editor 构建入口复用 r2 日志 C204F23C3AA7，运行时不变。两次 Unity 构建后以 restore.ps1 -RunId 恢复，1840 文件相符。r14 采样最低可用 RAM 3.902 GiB，采样最大磁盘增长 152 MiB。

本地 android-front-20261221-r14/AllScenesValidation.apk，80285964 字节，SHA256 1dbbffb9b09182fd323bb8012272f0fdcfc84210bb3c7f222ab98247d6db6587。verify.py android-front-20261221-r14 已核验 com.yn.picmagicmr.validation、v2 签名、CRC、对齐、474 项导出、BridgeStereoFusion 首场景和全部 15 个场景。初验沿用上轮新增属性导致元数据变化的断言失败。核实本轮未改元数据后改为要求逐字节相等，另核对 Receive 方法体变化。16 个原生库仅 libil2cpp.so 变化，Build ID c9a7b7dd1d0c03dc6255f8ab19c62ae3386455d1 与 r6 相符。ADB 无设备。未验证 PICO 双眼透视、真手势或生产权重。PC 识别服务另行运行，APK、原始日志留本机。

## SHA256

- Reports/android-front-20261221/AllScenesValidationBuild.cs.stage  5d97e5d6861ca20a563e4e714534e130321850fced6d74cac7feb1cb3ece19fe
- Reports/android-front-20261221/ResourceBoundedAndroidBuild.cs.stage  1f1d050bc578c9e4423b502683add61603d382f9beb0044165856737bbbdbf3a
- Reports/android-front-20261221/acceptance.json  93656bae8fb33101aeae8abefe94842f306e0ef89c5c55427722d40bbceef06a
- Reports/android-front-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-front-20261221/candidate-input.json  0784c3239b3d5f5397bd76621b0aa07fc94c57924ec20f659bf6da6aea7f5ab1
- Reports/android-front-20261221/check_preflight.py  aa6940344b7ef4e018245e44c655484a729e0e667fed273982e65eff0dbcf8aa
- Reports/android-front-20261221/database.ps1  1002631323e2ba0121d06fbf49f2540cad8dd8141845e381620a2eb5b8b13267
- Reports/android-front-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-front-20261221/native.json  edecda7917effe7081d56d8fbc4a3c959b8f530bb94d5d66cbcfcf2c96757177
- Reports/android-front-20261221/native_check.py  e62dc4acda31b93862e443dbc3fb02a276e0eea1a88ec95e71731c10e1c65558
- Reports/android-front-20261221/preflight.json  da2d290379d3787c026298a1732667022ccd18da62ae0cc950ae154a47821698
- Reports/android-front-20261221/repack.ps1  829e658b1ce8a986928de42979097a3da5269914b713adf41a1c91e51f4cfc7e
- Reports/android-front-20261221/restore.ps1  55aa0179869fe30f82bba13eee7c53c36d28a141efdbc8ff8d13e9b392c0d364
- Reports/android-front-20261221/run.ps1  eda6b2984696d72661776e781dcbbac942980907c2bbc080e03091f7a173693d
- Reports/android-front-20261221/split.ps1  665ead1d79ffd84dd5661370ac34950d5e4ff24808ee4ea34b2f0bf24c8e782a
- Reports/android-front-20261221/variants.py  de833a2fa13464f6e6ed59f4ca9a8af929090af5f7d563e5eb2587d33726e2e5
- Reports/android-front-20261221/verify.py  52589bf535d2fcb5cd8f023af27636a0687dce350be5a906e787e90e26476512
- Reports/android-front-20261221/verify_inputs.py  b03bafd620012cd5e6f03fe1ea9c5e8f3f7fb6bae5700f0e3d94341e26b3a47a
