# 打人柳补光与开箱 Android 验证包

源提交 0736325ca2fba9f27012d3a37a6598270c4c3588。对照 [极光包](../android-aurora-20261221/README.md)，1860 项输入中仅 NaturalTreeLeaves.shader、ParkActor.NaturalTrees.cs 改变。见[四季回归](../season-fronds-20261221/README.md)、[柳树补光](../willow-fronds-20261221/README.md)和[主场景时序](../willow-clock-20261221/README.md)。

Unity 6000.0.33f1，Android 工具来自 6000.0.26f1 目录。隔离工程 r2 原始预检，r5 单工 ARM64，r8 类型库，r14 两份临时 Editor 文件用带预检日志哈希前缀的记录替换已执行检查，运行时代码不变。1840 项工程文件恢复。r14 最低可用内存采样 3.713 GiB，磁盘增长最大采样 152 MiB。

本地 android-fronds-20261221-r14/AllScenesValidation.apk 共 80277792 字节，SHA256 4c702528f066fc9218d1e93aee880b3dbee5cf7e428f9effe90b9ac4d290e93c。签名、对齐、CRC、15 个场景清单与 474 个导出文件核对通过。ARM64 Build ID a7c7489d608e160b8fe5f2e4d4b6a9a776350b44 与编译产物一致，生成代码检查柳枝颜色、金币起点和分排升起。元数据与极光贴图不变，原生库已变更。校验器最初重复列入树叶着色器并误判元数据必须改变，两项已修正后复核同一 APK。

解包核对树叶 8 组 GLES3 程序。4 组正向渲染片段程序含新版补光，涵盖单眼和双眼，顶点程序及其他 4 组不变。ADB 未检测到设备。以上为包检查，正式树权重、真实手势、冷启动及 PICO 画面待验。

## SHA256

- Reports/android-aurora-20261221/README.md  2be387868c592be8173df3bed94d4c4fdeb43d447d345d639043be6520f4e512
- Reports/android-fronds-20261221/acceptance.json  58ad4c9497f9a41c365be37c6915312d9fff5d71a6352aa25ed1c57bbe54cc1d
- Reports/android-fronds-20261221/preflight.json  09a9cb6e18676a13071865cfb281dfc2fa9d46e3a708a6fac692f0c169df8043
- Reports/android-fronds-20261221/candidate-input.json  48e7cdfc69cc75f898e59279be54331ab7afc88891efb9e6c6451d7091025610
- Reports/android-fronds-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-fronds-20261221/native.json  a093c9475d0cb7a23186d4a6912dac92a300f4956c27c703ffb9d10a4f896f23
- Reports/android-fronds-20261221/verify_inputs.py  b03bafd620012cd5e6f03fe1ea9c5e8f3f7fb6bae5700f0e3d94341e26b3a47a
- Reports/android-fronds-20261221/verify.py  d29e0054aa6cb2b6caf3fa7410014767cb90c91af113f4abcbccee5e68b2e7d9
- Reports/android-fronds-20261221/variants.py  de833a2fa13464f6e6ed59f4ca9a8af929090af5f7d563e5eb2587d33726e2e5
- Reports/android-fronds-20261221/check_preflight.py  aa6940344b7ef4e018245e44c655484a729e0e667fed273982e65eff0dbcf8aa
- Reports/android-fronds-20261221/native_check.py  1a583275cf7fb6b2f222e697d95f9f5f00345370d89883b55ab932ef8909bea7
- Reports/android-fronds-20261221/run.ps1  c4a1c3c76fe910eed567db6d149ca31cfa085f6d077568038779f0c9969a0117
- Reports/android-fronds-20261221/restore.ps1  9d5bf56b123d2af79388411488a69468253d94e05644af175932cc914b107c78
- Reports/android-fronds-20261221/split.ps1  791b1c9eb3379b76d9147684196e2722ac338f9f4f7032049c344f3bf747b3c9
- Reports/android-fronds-20261221/database.ps1  a4aa34a2dc34bb7e1f676a1530e7a5017b3424da29d24992886d4ff72bbd57cc
- Reports/android-fronds-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-fronds-20261221/repack.ps1  43f1855d54f1052d53b91858e5f0114fd13acf04f72fa44351b13863d1a69872
- Reports/android-fronds-20261221/AllScenesValidationBuild.cs.stage  96d377817f0c620d0b1bcfd083ce50b0c8dae1cbdbc5a202e7a83e2558e8004a
- Reports/android-fronds-20261221/ResourceBoundedAndroidBuild.cs.stage  c7b56130304ac730aa6b697f460a3e901cccaeb66a2bc3218cbf0ec8215e9b5f
- Reports/android-fronds-20261221/android-fronds-20261221-r14/apk-source-assets.json  3e70e301a9b1ccaef79f2317c357382e4431c04f97953797df18b3be33464f53
- Reports/android-fronds-20261221/android-fronds-20261221-r14/apk-structure.json  dd6ffe8a4e2a707f95e263d7eadd3c7cff07bedba3165a51610c2b73077eae74
