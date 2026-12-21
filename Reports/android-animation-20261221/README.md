# 动画整合 Android 测试包

2026-12-21，源 mr/jc 8d9a776cb93052f1ee9e5188d56309ca3462f8a0。相对 cb7f1a706df863146b3d551d97889434fd6899d0，1858 项输入中修改 ParkActor、ParkActor.NaturalTrees、NaturalStatueStretch 和仅编辑器使用的 HciSeasonTreeChecks。关联[四季树](../season-face-20261221/README.md)、[打人柳](../willow-interrupt-20261221/README.md)、[石像](../statue-onset-20261221/README.md)及[猫狗](../pet-distance-20261221/README.md)。

本机 android-animation-20261221-r14/AllScenesValidation.apk，80,024,780 字节，SHA256 f73f98adbb7d6def4907fd83a41439126ed7b6c925e402a3702027109f4bbb23，包名 com.yn.picmagicmr.validation。仅提交验证材料，未发布安装包。

- [预检](preflight.json)核对六组检查及 1840 项还原。单工执行 run、restore r2、check_preflight、split、native_check、database、repack、restore r14、verify。最后打包仅替换两处编辑器调用来复用同输入的预检。r14 最低采样可用内存 3.481 GiB，最大采样磁盘净增长 151 MiB。
- [原生检查](native.json)核对树疤光轨、柳枝衔接、树脸、石像采样和爱心轨迹等方法。Unity 生成的 RoomPhotoTransfer_Draw 和部分手势函数分片编号改变，已按定义定位并核对。ParkActor 的树木分部类按编译产物核验。原生目标与包内 ARM64 Build ID 同为 1bf950634a1650cf66e5a8c7c02634025011ebdc。
- [包验证](acceptance.json)通过 v2 签名、CRC、zipalign、15 场景顺序、16 个 ARM64 库和 474 个导出数据文件匹配。BridgeStereoFusion 首发。与上一包共有的数据文件仅 4 项变化，详见 changedData。保留 [Unity 回执](android-animation-20261221-r14/apk-source-assets.json)及[包结构](android-animation-20261221-r14/apk-structure.json)。复查依赖本机日志、缓存、旧包，重建需独立目录并重新核对构建图及产物哈希。

ADB 设备列表为空，未安装。真实双目识别、手势、透视合成和 PICO 性能未验收。

## SHA256

- Reports/android-animation-20261221/acceptance.json  f1012e26f832c398506ceaff7ad0a48b2d4a6e0743a3970d694f474bc21d5f29
- Reports/android-animation-20261221/native.json  4435bc89e53c3694efb2102c79af5e656e3add2423723fbc6a9712a49c0dfcdf
- Reports/android-animation-20261221/preflight.json  8c0c1b810c8482670bd0a169b4c0de16e2442128cdca0ac15d30e71fa704b2c4
- Reports/android-animation-20261221/candidate-input.json  262ed861892551ff4a637e02b2d9e2d6b23139fb026a2f6af69b32f9c0913c00
- Reports/android-animation-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-animation-20261221/run.ps1  ec618f95e41af332dfd6b910452f11bb05c8485f68f39d866bd6b34fa445dadc
- Reports/android-animation-20261221/split.ps1  7225a110468a568d32465b16d0fc2afaa12ee418af48eef3a35ccb69cdcf315e
- Reports/android-animation-20261221/database.ps1  cbf437cbdd104124af3092240b5cea13b091bf6f76365d4eeb2701d5aaf6f4f0
- Reports/android-animation-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-animation-20261221/repack.ps1  023b44112f75a2f688acae5f42f813ea852f1201de15358fc48e16f7d127d2fb
- Reports/android-animation-20261221/restore.ps1  80eb1b86b304352468935129799ba50b536b0272fb6ceffaf2d577e73bf5b822
- Reports/android-animation-20261221/check_preflight.py  c70d134d1141f357a89dfbcef8de1c8a41ca18d15c81b334445007973638d158
- Reports/android-animation-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
- Reports/android-animation-20261221/verify.py  678fec65d8d79d05d54dcc31d1a64c87d56d0c1a08b38dcecdd2f9c3cf042fae
- Reports/android-animation-20261221/native_check.py  e138f861ab5cce446426c98c47edc086b9c2c9d4fe0e190a825a652f0e9c12bd
- Reports/android-animation-20261221/AllScenesValidationBuild.cs.stage  0d7b9b41950107c99adca3e8737653643a2069e5a10de1956485278130ef7529
- Reports/android-animation-20261221/ResourceBoundedAndroidBuild.cs.stage  313c7c87340981dd1ad1d1a7f865d8f2c9401c9d492e4555580dd7a6266efc0d
- Reports/android-animation-20261221/android-animation-20261221-r14/apk-source-assets.json  e1803185432306ab6e0156c15cca4bd2ddb279a95d15b27f03d124fd23286f07
- Reports/android-animation-20261221/android-animation-20261221-r14/apk-structure.json  7cc34e14fba18fa69d3de2f8aa61fcca50d8f445edbfb2ec7e3011633c4721bd
