# 透视出租屋湖面遮罩 Android 验证包

2026-12-21，生产输入源自 mr/jc 12f01df9e5089968e3c7c2cddc677cdf0fb23dbf。对照 1858 个 Git 文件，较 android-canopy-20261221 仅 RoomMagicVisual.cs 和 RoomPassthroughStyle.shader 更新。安装包保留于本机 android-lake-20261221-r14/AllScenesValidation.apk，80,013,440 字节，SHA256 3ee25326b798389169f4cff232d936b49270c0febe77887528ab8954ca30d660。旧包保留。

## 构建与核验

1. run.ps1 r1 单线程准备代码生成，针对上次类型库内存异常调整本阶段托管堆上限。自然模型、共享交互、场景、双目、F2G、透视预检通过。按哈希还原设置及 XR 文件。采样最低可用内存 3.133 GiB。
2. split.ps1 r4 分离编译 ARM64。native_check.py 确认 RoomMagicVisual.SetWindow 写入展开进度、读取世界到局部变换并写入材质矩阵。database.ps1 r8 独立生成类型库。repack.ps1 r14 对照预检源码和日志，仅替换两处编辑器检查调用为复用日志标记。最终阶段采样最低可用内存 3.455 GiB，磁盘增量采样最大 154 MiB。四阶段均未触发资源停止。隔离工程 1840 项已按哈希还原。
3. verify.py android-lake-20261221-r14 已核验签名 v2、对齐、CRC、15 场景顺序和首场景 BridgeStereoFusion。474 个导出数据文件逐项匹配包内数据，3881 项来源含 42 项必需资源。独立编译与包内原生库 Build ID 同为 6bdabc14f765a7837da0d196bb65a53fabfad217。新元数据含 _WorldToLake 与 _LakeReveal，旧包均无。旧验证器要求 15 个对照资源零变化，首次检查在此中止。逐项确认后限定仅 RoomPassthroughStyle.shader 必须变化，其余 14 个相同，重新完整核验通过。

脚本含本机目录、生成图及本次产物哈希，复查依赖本机原始文件。详见 [安装包检查](acceptance.json) 和 [编辑器斜视检查](../lake-angles-20261221/README.md)。ADB 未列出设备，未安装，头显双眼画面、现场识别、真人手势和实际性能待验。

## SHA256

- Reports/android-lake-20261221/acceptance.json  b9a84a8f3a92dd6d82c1207682bab2a3e70a67656c8aa3f13a49275e5c6025c8
- Reports/android-lake-20261221/AllScenesValidationBuild.cs.stage  2c0ede62dfa8e23377aa560d7ca9a2d713e8e068a57edeaf27b2ce035722330a
- Reports/android-lake-20261221/before.json  81bc4424bf79df790dd57838720a312ffe18fc9072e00125e6c1e1ad67d16169
- Reports/android-lake-20261221/candidate-input.json  40b7edb6eec1ec634fec65f328f3908156b00d2f31224a8804446695eb9659bb
- Reports/android-lake-20261221/check_preflight.py  3a0b4c8c702c5d92b4e91f5b01fe1a08dcd7add8129e67a406c8426a28c47b67
- Reports/android-lake-20261221/database.ps1  22a7678db6acc049ac1c1232bcf21c4b70e5e82fc37ae00e1061ccae7d962500
- Reports/android-lake-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-lake-20261221/native.json  43d6f311a795c8ca7b2e4f602109ab84574f3d9fa5d54d686372b29a08e9c544
- Reports/android-lake-20261221/native_check.py  1407f2a984242359ff295fbba0473c1ab5c680abcb6e25ea67d25e1718cdd33e
- Reports/android-lake-20261221/preflight.json  6235aceea06e5f7b4d76171daf6444d04849fbda0c5002f416c514d1b90fe8b8
- Reports/android-lake-20261221/repack.ps1  bbff0a76daf2e764b9d573eea6e47713d0222570b6ff8a0978e1a15e7d90edfd
- Reports/android-lake-20261221/ResourceBoundedAndroidBuild.cs.stage  af4f7b3dfb5eb55bcf42889884271d5a34bb5d7f809d1f4a1c3e8040e5e6859d
- Reports/android-lake-20261221/restore.ps1  456edc78f9ee7bd5836802d73c8b38ab6e930c7a3637e153af2609ac44dbaa22
- Reports/android-lake-20261221/run.ps1  4e7e8d25e8a70e038cc13f72bb2bdf8d7c2cbb6a6c308a923fba4ebc3b595bd3
- Reports/android-lake-20261221/split.ps1  f4eb861f630ce460dac4677e2841ce82d41d999022620cce19a6a6096b7e1cf9
- Reports/android-lake-20261221/verify.py  9c8368bb4bfe53b8118841ae47742df90c4386d4c16c65a6ff8508ef3fdddd40
- Reports/android-lake-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
