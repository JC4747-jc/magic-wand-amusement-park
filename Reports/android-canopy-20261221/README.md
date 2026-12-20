# 树叶、光弧与菜单 Android 候选包

2026-12-21，来自 mr/jc 72cd28327be6e7fecf8988b38a1c5305a87732a1。1858 个生产输入按 Git 原始内容检查，相对 android-distance-20261221 仅改 ParkActor.cs、ParkFeedbackMeshes.cs 和 ParkSharedInterface.cs。保留旧包。新包仅存本机 android-canopy-20261221-r14/AllScenesValidation.apk，80,011,776 字节，SHA256 23c72c175f218cff9d444bb2f87616b69d593d8065e570315d2cfb0f1cefd5be。

## 分阶段验证

1. run.ps1 r1 检查自然模型、共用交互、15 场景含 14 必需场景、双目、F2G 和透视。类型库生成发生托管内存异常。仅使用已完成的检查结果和代码生成图，按原哈希还原 XR 文件、设置并移出临时测试产物。check_preflight.py 核对日志、输入与还原。
2. split.ps1 r4 单线程独立编译 ARM64，native_check.py 提取 5 项方法定义和文件哈希，涵盖叶片生成、春夏颜色、树根弧线宽度与旋转、菜单尺寸与偏移。database.ps1 r8 单独生成类型库，确认成功。
3. repack.ps1 r14 核对同源输入后复用 r1 的检查，只替换两处编辑器检查调用为日志标记。最终构建未见内存异常。还原设置后逐文件确认隔离工程 1840 项。四阶段最低可用内存采样为 3.137、4.351、5.490、3.294 GiB。最终阶段磁盘增量采样最大 151 MiB。脚本含本机路径和本次阶段哈希，新构建需重新核对生成图、日志和库。
4. verify.py android-canopy-20261221-r14 使用前后两包、生成代码、构建日志验证。包内 ARM64 库和独立原生编译 Build ID 均为 1a4574f952fa195c736838233989200e764197ae，五项方法与最终 IL2CPP 备份一致。BridgeStereoFusion 首场景，共 15 场景。核对 474 个导出文件、3881 个来源中的 42 个必需资源、签名 v2、CRC 和对齐。15 个对照资源二进制无变化。详见 acceptance.json。

ADB 设备列表为空，未安装。包检查未覆盖 PICO 画面、手势、现场识别或设备性能。生产树权重待验。另见[桌面菜单检查](../canopy-menu-20261221/README.md)和[叶片对照](../canopy-blade-20261221/README.md)。

## SHA256

- Reports/android-canopy-20261221/acceptance.json  5f27d82dca34bc06d3afd451c2319a5aabd6cdb8ea65364b4d3de05858c24d82
- Reports/android-canopy-20261221/AllScenesValidationBuild.cs.stage  d21d343d1c9c45a8a29ccadae487fe85ea5d673bcbe0280fbd8ec24af17e8b4a
- Reports/android-canopy-20261221/before.json  3ef2f6a34354789a27885d2933a3a197f8728714ea2d36c0a5c450e1e5c0c893
- Reports/android-canopy-20261221/candidate-input.json  9a9429282522c574d76361c04f713465198f148a6183fda36856d59a79ee1f4c
- Reports/android-canopy-20261221/check_preflight.py  3a0b4c8c702c5d92b4e91f5b01fe1a08dcd7add8129e67a406c8426a28c47b67
- Reports/android-canopy-20261221/database.ps1  b0714d13b8ffee91816f69a2079a6d5f198e044e06a2b9725c70567ba2cd4ac9
- Reports/android-canopy-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-canopy-20261221/native.json  25a135c9c918c1c7e32d42476c8681cf47ecfd301f3a157c1655c692f665dbda
- Reports/android-canopy-20261221/native_check.py  b5dc638749df4d04dc430b5b8f101671fe7706b31b2f3497f6fd02bc9ecf9c32
- Reports/android-canopy-20261221/preflight.json  e9e195e19abd0ddc13067181714abae7cd1ef999608f39d30ac02901ce68d92f
- Reports/android-canopy-20261221/repack.ps1  dbb06aaed26c11237e7e4873a284155a6d31a99250252f01d8e45dd5067c3ec6
- Reports/android-canopy-20261221/ResourceBoundedAndroidBuild.cs.stage  63e570aac3ee5c01263e80a5503374e68212a1e91b4ea15afbe989086503aed0
- Reports/android-canopy-20261221/restore.ps1  4e85823082f5df0da286580d89fd3f5981f97c518a7b6716306e509c17d5fe31
- Reports/android-canopy-20261221/run.ps1  8fed50be07d903aaec779dddc9c972a341ede9e1b3cf9de9862ea22ceb707428
- Reports/android-canopy-20261221/split.ps1  b7ae5e5306e17e26ed1efd2dc0ed51fa13a7bd97622a44d64e37c13ebe5cc2c8
- Reports/android-canopy-20261221/verify.py  464f9601b973011eff166eeeb815b8e9f038566aba4555d3f7caad03b74ac210
- Reports/android-canopy-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
