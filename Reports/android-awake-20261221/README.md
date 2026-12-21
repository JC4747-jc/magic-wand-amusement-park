# 四季树与虫类动画 Android 验证包

2026-12-21，源 mr/jc 332a3e4a40098537c3a9246efecdc4ab92835dca。1858 项原始输入逐项对照 Git，较 android-lake-20261221 仅 ParkActor.cs 和 ParkActor.NaturalTrees.cs 变化。本机 android-awake-20261221-r14/AllScenesValidation.apk 共 80,012,224 字节，SHA256 8c9638c350ca421413cd9ca5c374b03edd2aae12e42c34adbed407d529afdccd，包名 com.yn.picmagicmr.validation。保留旧包。

## 验证范围

1. run.ps1 r1 串行代码生成，模型、交互、场景、双目、F2G 与透视预检通过。split.ps1 r4 完成 ARM64 编译。native_check.py 核实六拍偏移量、树脸眼睛尺寸、睁眼与微笑时序、曲线绘制及原湖面遮罩。见 [原生代码](native.json)。
2. 等可用内存回到 6 GiB 以上再运行 database.ps1 r8，复用已验证的类型库。repack.ps1 r14 只将两处编辑器预检调用换成同批预检日志标记。预检与打包阶段采样最低可用内存分别约 3.19、3.58 GiB。打包阶段采样最大磁盘增量 151 MiB。四阶段无资源停止，按哈希复核 1840 项隔离工程文件已恢复。
3. verify.py android-awake-20261221-r14 核实 v2 签名、对齐、CRC、15 个场景且 BridgeStereoFusion 首发，474 个导出文件与包内逐项相符，3881 个来源中含 42 个必需项。15 个抽查资源和上版相同。包内出现 treeWakeTime、lastTreeJoy、PoseTreeSmile，独立原生编译与包内 ARM64 库 Build ID 均为 7b8d5c85617c67b9120ca1accf96a5bdd473a1c5。见 [检查结果](acceptance.json)。

脚本引用本机路径、构建图和产物哈希。ADB 未列出设备，未安装。对应的 [虫类](../bug-clearance-20261221/README.md) 与 [四季树](../tree-face-20261221/README.md) 画面来自桌面回放，PICO 双眼画面、现场识别、真人手势与性能仍待验证。

## SHA256

- Reports/android-awake-20261221/acceptance.json  ef89fc41b95af5e5f6c4d96b7d04ca83d8f48fde495252493ff3965a875a85e6
- Reports/android-awake-20261221/AllScenesValidationBuild.cs.stage  726372b1c5c26585886e4f699b212e1c66c388a37974213b88f8c058b11138d5
- Reports/android-awake-20261221/before.json  35709960236b2ebc8a9d171e24792be272fc5be351a1d0d2e0f354ebc9c641f9
- Reports/android-awake-20261221/candidate-input.json  9959bb360200d349e891d0a0356c3a7548147670cb78e844c6c886e5868cad55
- Reports/android-awake-20261221/check_preflight.py  3a0b4c8c702c5d92b4e91f5b01fe1a08dcd7add8129e67a406c8426a28c47b67
- Reports/android-awake-20261221/database.ps1  e513d98fc958002fa0c28a921330670d83e925158c84436bc29a35ae0e6732f1
- Reports/android-awake-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-awake-20261221/native_check.py  6e3100b8feff68c068d3303d6b014b556d760f30c8232a71ed9c42e1ec2c75fb
- Reports/android-awake-20261221/native.json  e056e4ce2d4a098a88018ea9b56f3ae440b1b1d9722ce9cf3a96c20f345e6a2c
- Reports/android-awake-20261221/preflight.json  534752cbbdf277f4e25a52dd89b9ea4daeade12fea557e002fb70e7be4622d43
- Reports/android-awake-20261221/repack.ps1  dc61c8812c281d5f2d45bf1b83d32ebdf91bf15dbe1d58528a2747b5eb1e68e5
- Reports/android-awake-20261221/ResourceBoundedAndroidBuild.cs.stage  b860bfe8bf339ba00794f809a1557779e358c3ed1d8f2ab85c1a49bc949dc93c
- Reports/android-awake-20261221/restore.ps1  bb7a6aa8e6a3d5d5cf8a6adc336268c42ae9ce7e6abe97a2207cdb9688715a13
- Reports/android-awake-20261221/run.ps1  1dcb5aed59e040bb244a73f9934d3342eecc6332942b6347c3566e431eac8405
- Reports/android-awake-20261221/split.ps1  176679066cdb7470aa7811721bdb6312e55257a847c2b18b7fec6273ba2760e5
- Reports/android-awake-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
- Reports/android-awake-20261221/verify.py  4eb86cff1b372e2e372ea57bd705efd3b4ea9e6a4acd9c54acc4bb64f8ee505f
