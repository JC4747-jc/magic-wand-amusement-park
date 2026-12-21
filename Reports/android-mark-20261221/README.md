# 柳树印记与多目标定位 Android 验证包

2026-12-21 17:22 +08，源 mr/jc cbc89b7a4fdc51db76d91b7352a493f91a9bd97d。相对[前包](../android-treetrack-20261221/README.md)的 1860 个构建输入，只有 ParkActor.NaturalTrees.cs、ParkController.cs 和 ParkStereoReceiver.cs 改变。构建清单外有 12 个编辑器测试文件。Unity 编辑器证据见[印记前后对照](../willow-mark-20261221/comparison.png)和[多实例回放](../tree-identity-20261221/README.md)。

r2 原始源码预检覆盖场景、模型、共用交互、双目、姿态、透视房间。r6 单工编译 ARM64，native_check.py 核对生成代码的重复编号过滤、有效定位收集、漏检后清除暂存、光带网格创建、旋转、缩放和销毁。r8 生成类型库。r14 只在两个编辑器入口复用 r2 日志 015F6A8D0108 对应的检查，运行时输入不变。按原哈希恢复 XR 文件和项目设置，核对隔离工程 1840 个文件。r14 最低采样可用内存 4.089 GiB，最大采样磁盘增长 152 MiB。

本机 android-mark-20261221-r14/AllScenesValidation.apk 共 80283472 字节，包名 com.yn.picmagicmr.validation，SHA256 5cefc465d86b6445486b8f91591cb5d588b1440f4c95ff77be93179f03a9c5e0。v2 签名、对齐、CRC 和 474 项导出文件通过。首场景为 BridgeStereoFusion，15 场景文件、极光纹理和树叶着色程序与前包一致。16 个库仅 libil2cpp.so 改变，Build ID ae6e9272dfae29fc1d2369277741ed3a72c872c8 与 r6 一致。全局元数据出现两个编号集合、EndTreeFrame 和双弧网格字段，旧 willowWisps 已移除。

仅提交验证报告、清单和脚本。APK 与完整日志留本机。ADB 未列出设备，未安装。包静态核验无法确认真实双树识别、双眼可读性、真手交互或 PICO 性能。

## SHA256

- Reports/android-mark-20261221/acceptance.json  d3ca9f28da5c5107dc2a84fe07fa7280e28ea4a01e5e74b37f5957332fcf3056
- Reports/android-mark-20261221/AllScenesValidationBuild.cs.stage  b6daafc92bebabbf556d11c1661bd274adfd4e7e49dd9242c1eaa19b6ed85459
- Reports/android-mark-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-mark-20261221/candidate-input.json  f12d79d63694c4f6f17ec47d055cb8b18170a27897517fb300990c851caac4d7
- Reports/android-mark-20261221/check_preflight.py  aa6940344b7ef4e018245e44c655484a729e0e667fed273982e65eff0dbcf8aa
- Reports/android-mark-20261221/database.ps1  bb78ddf64851c05654cf2f4369ec8ad7d9f05dfc0d40c2f5acf88e6c0d14b94f
- Reports/android-mark-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-mark-20261221/native.json  36e4ed25fb2dbfe4e79db5fa7ce74aab621dd2877b1690d1388bebbfcc192f29
- Reports/android-mark-20261221/native_check.py  aa30f6ab813c6fbb95e7fcf1a390fcd84f3034e138c3a91e72151bf9019bd6c9
- Reports/android-mark-20261221/preflight.json  4865d6bbbc20ec5fa37fb1097f53dad11120a92f18209455f3c5384ef3ee65ac
- Reports/android-mark-20261221/repack.ps1  399bb52e49320907eb2a8ed8018f1d9148a192fd2383279c0539e2a434fe0251
- Reports/android-mark-20261221/ResourceBoundedAndroidBuild.cs.stage  01cfa62f7533b6676cdcf73d46c193b56c4395c82403c67b551a2891d2422288
- Reports/android-mark-20261221/restore.ps1  4006e6008301b04461ad9b590ed7bed5b82c78ab72050b3023d261fbf722b438
- Reports/android-mark-20261221/run.ps1  96d8fd3bd5b6ab63fd8dde46a57b9b441d32e8009ae4971212df02fbb688bfc9
- Reports/android-mark-20261221/split.ps1  f6cdee058af1cb52ea7807c115eae8991eff937b46bfa718e8f59ce0f16fd90c
- Reports/android-mark-20261221/variants.py  de833a2fa13464f6e6ed59f4ca9a8af929090af5f7d563e5eb2587d33726e2e5
- Reports/android-mark-20261221/verify.py  4cecc63eb3e3a0dbdb7e3d521c48bd639746db303068585891f4e3de09e7370e
- Reports/android-mark-20261221/verify_inputs.py  b03bafd620012cd5e6f03fe1ea9c5e8f3f7fb6bae5700f0e3d94341e26b3a47a
