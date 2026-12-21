# 极光湖光带 Android 验证包

2026-12-21 15:42 +08，源码 a631251c470632bd0b51899209d2874c7e122f70。相对 [上个包](../android-binding-20261221/README.md)，1860 项输入中变化为 RoomPhotoTransfer.cs 和 ParkStereoReceiver.cs。12 个编辑器测试文件在清单外。

r2 通过全量预检，隔离工程恢复 XR 文件及项目设置。r5 发现沿用旧依赖图哈希，编译前停止。核对 r2 日志及输入后绑定新图，r6 单工生成 ARM64，r8 生成类型库。r14 复用 r2 预检日志 BE07AC3A46AB，临时改动仅为两个 Editor 文件中的重复检查，运行时文件完整。隔离工程 1840 项恢复。r14 采样最低可用内存 4.585 GiB，最大磁盘增长 152 MiB。

本机 android-wisps-20261221-r14/AllScenesValidation.apk，com.yn.picmagicmr.validation，80281100 字节，SHA256 6ab36ef56cb3fed0e13137ad1a9de3ae038a97c8e15b3b0f10ef25562c3ab44a。通过 v2 签名、对齐、CRC、474 项导出文件核验。15 个场景文件、极光纹理、湖景及树叶着色程序与前包一致。16 个库仅 libil2cpp.so 变化。生成代码检查光带参数及接收时序，包内 Build ID a5136be12641cff2ea60bbdb48db39dfc308ccff 与 r6 一致。旧校验预期元数据变化，本次核实全局元数据逐字节相同，改为要求相同并排除编辑器模拟字段。

复核用 native_check.py 和 verify.py android-wisps-20261221-r14，需本机日志、缓存、工具链与前包。只上传证据与脚本。ADB 未列出设备，未安装或验收 PICO。

## SHA256

- Reports/android-wisps-20261221/acceptance.json  3a2e734ebd5a1d122234350478c982409889d33f36ea13e1cb3c689c686b6149
- Reports/android-wisps-20261221/preflight.json  63481ac9db98a8ae58b0f3d522e2f3b868b987488e77edd6a6bbbf0b63a446f2
- Reports/android-wisps-20261221/candidate-input.json  28269d089a46ed141876f73c4224912f1902b0151ee456d9f1b2256d2816f8f2
- Reports/android-wisps-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-wisps-20261221/native.json  5f9b595f816d29374dd32d48f912a85b1b4769459551fee7cebb0a82949b4d34
- Reports/android-wisps-20261221/verify_inputs.py  b03bafd620012cd5e6f03fe1ea9c5e8f3f7fb6bae5700f0e3d94341e26b3a47a
- Reports/android-wisps-20261221/verify.py  d9b8612b366e83cccb4f2b420d6e9d31bbbe42babe8e3171e6c1d62044ea2c32
- Reports/android-wisps-20261221/variants.py  de833a2fa13464f6e6ed59f4ca9a8af929090af5f7d563e5eb2587d33726e2e5
- Reports/android-wisps-20261221/check_preflight.py  aa6940344b7ef4e018245e44c655484a729e0e667fed273982e65eff0dbcf8aa
- Reports/android-wisps-20261221/native_check.py  352394d679d6dab82639ef76136e8775c163f01ecfbacb9cce31b89fc1575031
- Reports/android-wisps-20261221/run.ps1  2ddce09157bf5019d45fdcec077af20ad657bfe467f4e5f662d14499d3f9927e
- Reports/android-wisps-20261221/restore.ps1  122b7df8021dcfbc7728b55a0812d300890b5a9e73fdffe3e8332ed279518b97
- Reports/android-wisps-20261221/split.ps1  d5babad2cee6a289cd2a28306842d20cff941df34af3c386a416aa0729c95ae3
- Reports/android-wisps-20261221/database.ps1  acaf120302b002aba88001375c6124a6e74fcf7773d5c8a395ccdf72f5dde94d
- Reports/android-wisps-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-wisps-20261221/repack.ps1  94c823eda211fa5cbfb0c92b7712b6aab081c73f8c372b53b054eb26ecc1e20a
- Reports/android-wisps-20261221/AllScenesValidationBuild.cs.stage  5d0d0985715d28320f72ec5598c123dc103f5605acebf8c93920a7ee10fb6c7c
- Reports/android-wisps-20261221/ResourceBoundedAndroidBuild.cs.stage  9929eacfa689b3b5784bf0d1dbdc0fc78d2600f78d02ed100e5217126eff0ebb
- Reports/android-wisps-20261221/android-wisps-20261221-r14/apk-source-assets.json  e279f8b4a280ced1d8cf91fb31d0f10a532e270e6b3bbb5bf5f5a323d9345503
- Reports/android-wisps-20261221/android-wisps-20261221-r14/apk-structure.json  e433af2bf7a0a99db85d686853a46c811b40ea7e203cf145f2edec3a12a7cb4e
