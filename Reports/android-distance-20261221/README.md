# 落叶、糖果和握拳保护 Android 候选包

基于 mr/jc 6507c7832a586fa926d9bccbd65e4bf6dd10c46f。1858 项生产构建输入相对上次 android-pigment 只改 ParkActor.cs 与 ParkController.cs。旧 APK 保留。本机 android-distance-20261221-r14/AllScenesValidation.apk，80,008,492 字节，SHA256 3e3f7f58d2896a656e974df4077a5c971c72c243ddb2728e67ffcba64719ad4b。仅上传核验材料和脚本。

r1 检查 15 场景含 14 必需场景、双目、F2G、透视、自然模型和共用交互。类型库生成报托管内存异常，按哈希恢复 XR 和设置。r4 单线程编译 ARM64，r8 独立生成类型库，r14 复用相同输入预检，只有两项 Editor 调用替换为预检标记。四阶段最低可用内存采样依次为 3.110、4.321、5.453、3.433 GiB。最后阶段最大磁盘增量采样 151 MiB。还原项目设置后 1840 项隔离工程文件逐一核对。不得直接重用旧构建图哈希执行新构建。

verify.py android-distance-20261221-r14 依赖本机前后两包和阶段日志。初次方法签名截取范围不一致，改为从 IL2CPP_EXTERN_C 起比较完整定义及文件。3 个方法均匹配独立编译，含小树缩放、糖纸加厚和握拳等待松开。包内库与原生库 Build ID b9d63286597ab5554d89a7284551dd4a4b26b62e 一致。BridgeStereoFusion 首场景，474 项导出、3881 项来源中的 42 项必需项、签名 v2、CRC、对齐通过。15 项资源二进制无变化。

ADB 未发现设备，未安装。树木权重仍未部署。包检查不能验收真实识别、手势、透视或性能。见[桌面出租屋](../room-distance-20261221/README.md)与[远景对照](../park-distance-20261221/README.md)。

## SHA256

- Reports/android-distance-20261221/acceptance.json  55c3b43fe2cd3e12d4d111d40c8ead5a9a2ce11902dc6e189262691895086cc6
- Reports/android-distance-20261221/AllScenesValidationBuild.cs.stage  a73b79efd47f4676160b483ebf63ef63d34b2df0fdeb674ce60d1847bb33fbfe
- Reports/android-distance-20261221/before.json  3ef2f6a34354789a27885d2933a3a197f8728714ea2d36c0a5c450e1e5c0c893
- Reports/android-distance-20261221/candidate-input.json  605ae4d45621c17a778235fec569f89ede0a5180ecf8c9e676483603b576dbc1
- Reports/android-distance-20261221/check_preflight.py  3a0b4c8c702c5d92b4e91f5b01fe1a08dcd7add8129e67a406c8426a28c47b67
- Reports/android-distance-20261221/database.ps1  d7a90070bfd50e984e8821bdd0156d6b7c64f4c0c60cac8659d326465928c2b7
- Reports/android-distance-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-distance-20261221/native_check.py  f01f9f912d2012b35ac817447452311389f5730647de65917d5a5e74771c5d58
- Reports/android-distance-20261221/native.json  6c223ead8c41759c70cdf965b2c1ab79e857d0d634d6a2c66d263cb02f40f8fc
- Reports/android-distance-20261221/preflight.json  66f092e408a6fe3771371071ed8b7c0183f7ed85b41394d650b814bfd9adbf9d
- Reports/android-distance-20261221/repack.ps1  6a4c0756dd6c685e6ecb18a25cf092e2ba9ef19ef91914de414d00453e333d8b
- Reports/android-distance-20261221/ResourceBoundedAndroidBuild.cs.stage  e174828a5b9840228ee927080ae12453e423fbba71af515aeb15145f00cd45b3
- Reports/android-distance-20261221/restore.ps1  bad3600f51d741a3bd2765c3f2dffde7b4bf95a95e41df4ef43f31e857ac8143
- Reports/android-distance-20261221/run.ps1  bf086309b18b8b9d89b4577e0d399a35b6f73499647aacc964cef7475e30bbae
- Reports/android-distance-20261221/split.ps1  e2e8c73d7b7baf681a64fddc4ba0edbac9c1216f81e420327ceb187edf437788
- Reports/android-distance-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
- Reports/android-distance-20261221/verify.py  c7b89257906346e355196598835d6d21b5c62f624d9ea03bb626ff640a09d841
