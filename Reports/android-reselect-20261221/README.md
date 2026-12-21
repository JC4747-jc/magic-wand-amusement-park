# Android 失跟重选验证包 · 2026-12-21 18:25 +08

来源 b43ccaf6be0b31f64fdab697eaa0105e4f7ad29c。1860 项文件匹配 Git，相对 android-barkview-20261221 仅 ParkController.cs 变化。[编辑器双目标与手势测试](../park-reselect-20261221/README.md) 采用合成输入。

按顺序用 run.ps1、split.ps1、database.ps1、repack.ps1 的 -Build -Run 与隔离 Checkout。r2 完成原始模型、交互、场景、双目、姿态及透视预检并准备代码生成。r6 单工构建 ARM64，通过 native_check.py 核实生成的 ProcessHandSample 在重选前无场景限定，检查 UI、释放、尺寸及平面确认条件，重选后返回空动作。r8 类型库完成。r14 仅两个 Editor 入口复用 r2 日志 BDF74FD95615，其余输入不变。r2 首次核对发现 XR 暂存、性能测试文件和项目设置差异，r14 仅项目设置差异，两阶段均用 restore.ps1 -RunId 对应目录名恢复后再核对 1840 项通过。

本机 android-reselect-20261221-r14/AllScenesValidation.apk 共 80284440 字节，包名 com.yn.picmagicmr.validation，SHA256 22d6243704fdf8d19a6fb78d3124c6fc6471e7e1328d7a6a19ac51d37d27bb95。verify.py android-reselect-20261221-r14 通过签名 v2、对齐、CRC 和 474 项导出比对。BridgeStereoFusion 入口，15 场景与极光贴图保持一致。原生库仅 libil2cpp.so 变化，Build ID e36966dcf63ca669aaa3de45552f27f2bf3e4c65 匹配 r6。r14 最低采样可用内存 3.987 GiB，最大采样磁盘增长 152 MiB。

原始日志和包仅留本机。使用 6000.0.26f1 SDK 的 adb devices -l 未列出设备。真实 YOLO、PICO 双眼与手势验收待做。

## SHA256

- Reports/android-reselect-20261221/AllScenesValidationBuild.cs.stage  c2956d109cffcd70abf7abb550518b146eb5234703d6debc15617dd43d165a7c
- Reports/android-reselect-20261221/ResourceBoundedAndroidBuild.cs.stage  642b1111a119e62b724b8a523227288017e910a55a1ee585f3b77fc63fec982d
- Reports/android-reselect-20261221/acceptance.json  042d6ce80432d540584d748bae65c5b9bbca2f37d93db2f181e2012cee3a1b87
- Reports/android-reselect-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-reselect-20261221/candidate-input.json  11fc45de5aa5d6c2a4ebf8df1edcb85bda17d4162aa21fcc90bcd43d8ab01598
- Reports/android-reselect-20261221/check_preflight.py  aa6940344b7ef4e018245e44c655484a729e0e667fed273982e65eff0dbcf8aa
- Reports/android-reselect-20261221/database.ps1  ed6780baf6555efec9309aeacd74f8099976a3074d013deadd46d527c048c876
- Reports/android-reselect-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-reselect-20261221/native.json  e4b91c14df24368652cde001480b46025507cb9fb70d85c372797a1448ec55c3
- Reports/android-reselect-20261221/native_check.py  e0a8df9305f4c816cc9f4eeb353b4b7a3989f80d94d818b7772632f73069b74f
- Reports/android-reselect-20261221/preflight.json  3d0b7659ebc5566bea6f2a194754f0390ee0f93f99521ea7a6a961c1f2d3a180
- Reports/android-reselect-20261221/repack.ps1  583d6862c277d86dcf31a3211bfed6bcc51796eb2341076840e23e7ca17938a8
- Reports/android-reselect-20261221/restore.ps1  b312a4b464ab826f372ffd1e639d3fb473725c52b4ab45a0c816b6f7362fd8fa
- Reports/android-reselect-20261221/run.ps1  eea42606b4c4cfdb6c80311f5fc972153bda96ef70d1729ec9811dc5d54dad90
- Reports/android-reselect-20261221/split.ps1  7f9ab528b3ad3091928a968ba1f5c46f1636b831855ab8b3cac452b4cb4a8c32
- Reports/android-reselect-20261221/variants.py  de833a2fa13464f6e6ed59f4ca9a8af929090af5f7d563e5eb2587d33726e2e5
- Reports/android-reselect-20261221/verify.py  6e87e9baf5f612b00837efae50754a8ff4db51c411fbfd3af08cd3f67b14ea7b
- Reports/android-reselect-20261221/verify_inputs.py  b03bafd620012cd5e6f03fe1ea9c5e8f3f7fb6bae5700f0e3d94341e26b3a47a
