# Android 追踪计数与宠物头位边界验证包

2026-12-21 18:52 +08。来源 eaf7e7b8a7f9d83b43701e16b778e34c9f4eb6f1。1860 项输入逐一匹配 Git 和 pet-head-bounds-20261221 的 v5 运行时输入。较 android-reselect-20261221 只改 ParkController、ParkSharedInterface 和 PetStereoHeadClient。参见[双盆重选](../plant-reselect-20261221/README.md)和[宠物接触](../pet-head-bounds-20261221/README.md)。

run.ps1、split.ps1、database.ps1、repack.ps1 用隔离 Checkout 依次运行 -Build -Run。r2 完成模型、共享交互、场景、双目、姿态、透视预检并生成构建图。r6 单工 ARM64 编译，native_check.py 核对 26 个生成方法，含排除虚拟和失跟对象、面板读取、头位确认及鼻尖四边检查。r8 编辑器类型库通过。r14 两个 Editor 入口复用 r2 日志 4844FE3ED3DC，运行时代码不变。r2 和 r14 用 restore.ps1 -RunId 对应目录名恢复，1840 项匹配。r14 采样最低可用 3.844 GiB，最大采样磁盘增长 151 MiB。

本机 android-headhud-20261221-r14/AllScenesValidation.apk 为 80282448 字节，包名 com.yn.picmagicmr.validation，SHA256 be8d2ac42d00026ce10ed53461fbb2c88f7447d34a04b310df7c845f5ce2ef4e。verify.py android-headhud-20261221-r14 核对 v2 签名、CRC、对齐、474 项导出和新增追踪计数属性。入口 BridgeStereoFusion，15 场景、极光湖贴图及检查的打包资源与前包一致。原生库仅 libil2cpp.so 变化，Build ID 1aad7eb679c3c58fc3d44aa4dedabd1cb0439106 与 r6 一致。

原始日志与 APK 留本机。可选宠物头位端口仍为零，PC 服务另行运行。ADB 未列出设备。没有真机双眼、真实手势或生产 YOLO 验收。

## SHA256

- Reports/android-headhud-20261221/AllScenesValidationBuild.cs.stage  5a3c35aa8bd3dd962a4fcc1639afcdf46bcfd22b42b043cda08939df87696279
- Reports/android-headhud-20261221/ResourceBoundedAndroidBuild.cs.stage  1370bd8132f00809f10924c38581804743fec5c01fa7f3ea700ce2b418542c4d
- Reports/android-headhud-20261221/acceptance.json  b9f7cb9d5722a89f13db620a1dc5cfb185631e244eb442c27aea230fc4b97d05
- Reports/android-headhud-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-headhud-20261221/candidate-input.json  c9beca07a081811c65c1e7dafb61e91b26782a0f80d636a997a5fc5b7e5591a8
- Reports/android-headhud-20261221/check_preflight.py  aa6940344b7ef4e018245e44c655484a729e0e667fed273982e65eff0dbcf8aa
- Reports/android-headhud-20261221/database.ps1  2c6ede3d1398250ed96f38add30e239b691c76a6c754eb493f19225225e12f62
- Reports/android-headhud-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-headhud-20261221/native.json  f625355192db6c86cba6b0af0130422269ff315c51c606fa880d566814177d45
- Reports/android-headhud-20261221/native_check.py  1c65013a5607fc0dfe3ef1f8a538582c1daa2d433802097704cbab262731e236
- Reports/android-headhud-20261221/preflight.json  a7341bd4a0f5533da5577212bfc40ba7450fce76ab7d5936e15ef50d95e30edd
- Reports/android-headhud-20261221/repack.ps1  412252f2abbb4fe06169c535518cd5a4c7308241c47018ab172ebb34e551666e
- Reports/android-headhud-20261221/restore.ps1  adf94672050c4450c36a87d4b88faa6342182aef2ef516a0d74374effa880da1
- Reports/android-headhud-20261221/run.ps1  da8a330565b0846e62e086945f995586a5c41fe6795c520da13ba4cf284f6fbe
- Reports/android-headhud-20261221/split.ps1  8d7b02a94024372f4a89ffed044d4c1082628fe13ec2081dbf09c6ea5894531a
- Reports/android-headhud-20261221/variants.py  de833a2fa13464f6e6ed59f4ca9a8af929090af5f7d563e5eb2587d33726e2e5
- Reports/android-headhud-20261221/verify.py  18b7dbe53059922f05c2f24a53db2eb55e698f6ec14b2e6ab40ac3559cd9efcb
- Reports/android-headhud-20261221/verify_inputs.py  b03bafd620012cd5e6f03fe1ea9c5e8f3f7fb6bae5700f0e3d94341e26b3a47a
