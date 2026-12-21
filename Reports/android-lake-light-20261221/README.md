# 出租屋掌心光束与湖景侧视 Android 候选

2026-12-21，源 mr/jc 08d37d9650bfa0ab4c51174b7a882e88ef47ef4d。相较 android-statue-light-20261221 的 1858 项输入仅 RoomPhotoTransfer.cs 和 SwanLake.png.meta 改动。桌面效果见[光束](../room-lake-20261221/README.md)与[三视角测试](../room-parallax-20261221/README.md)。

本地 android-lake-light-20261221-r14/AllScenesValidation.apk，com.yn.picmagicmr.validation，80,016,540 字节，SHA256 e3e0d4dbc6683b314eacec8fdd40d0e30b22dce8eb3ad564ec681bfd746bf5d3。仅上传报告和脚本。ADB 列表为空，未安装。PICO 双眼透视、真实手势、墙面定位、闪烁及性能待验。

- [预检](preflight.json)通过六项编辑器检查。r2、r4、r8 依次准备构建图、ARM64、类型库。r14 临时复用已核对的两处预检。Unity 导出后进入 Gradle，可用内存采样最低 2.954 GiB 触发 3 GiB 保护停止。隔离工程 1840 项已还原。后续直接使用同一次导出，避免再次同时运行 Unity 和 Gradle。
- offline.ps1 离线打包。首次 JVM 只暴露一个处理器，项目保护拒绝执行。恢复要求的两个处理器，Gradle 单工作线程，13 秒成功，最低采样可用内存 5.514 GiB，最大采样磁盘增长 76.32 MiB。缺 Unity 最终 BuildReport 和本次完整打包来源回执，不能宣称全部来源复核。
- [包内核对](acceptance.json)验证签名 v2、对齐、CRC、15 个场景和 BridgeStereoFusion 首发，474 项数据逐字节哈希匹配导出目录。对比旧包，除生成的测试记录和全局构建信息外，数据变化为湖景纹理。683×1024，11 级像素哈希一致，双线性改为三线性，mipBias 从 0 到 −0.45。
- [原生核对](native.json)验证掌心半径、光纹、振幅、蓝白色和退色阈值，包内 ARM64 Build ID 5ebd7a92055e16b784d73923732e82d01114d2e8 与编译产物一致。复核使用本地缓存和日志，脚本所列构建哈希只适用于本次产物。

## SHA256

- Reports/android-lake-light-20261221/acceptance.json  e9bb9228ea17088d7428047e0d94c72aaee170eb07cf56040676cdadd26a8cda
- Reports/android-lake-light-20261221/AllScenesValidationBuild.cs.stage  629238125a27bde26a3cc942a441171a649930ce590ad555eb1ef8a5cec9ba9e
- Reports/android-lake-light-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-lake-light-20261221/candidate-input.json  1b2d54509ccd09cd5ed2dbf962b8e6003da7606e028ac1430b9979dac3ba4c89
- Reports/android-lake-light-20261221/check_preflight.py  c70d134d1141f357a89dfbcef8de1c8a41ca18d15c81b334445007973638d158
- Reports/android-lake-light-20261221/database.ps1  bc880c747e9b07e26777fccfe09b11cf9d5fef9acc8ed77e9dd8f318d5d9babe
- Reports/android-lake-light-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-lake-light-20261221/native.json  f7dd816213a27702d3e978883153586fdeff69d3d9b54d0807ce340b7a7e0592
- Reports/android-lake-light-20261221/native_check.py  10563a81f4a60e8260c14361e136208c13bce678638325de32454f00532383c9
- Reports/android-lake-light-20261221/offline.ps1  2245a8d6a6219cec6d9ecfe400e548cbb8ef724a0d9aab363acef6d6dde02868
- Reports/android-lake-light-20261221/preflight.json  21bcfb8cbad72941b617f53d429d26cad9971898d87f1c8e7a92e696b64217da
- Reports/android-lake-light-20261221/repack.ps1  e98a8507f6cc05130f19c7750e4101687bf373911fb4f973ec13363bd43f9185
- Reports/android-lake-light-20261221/ResourceBoundedAndroidBuild.cs.stage  bb1d6c010ec693b7965d001f18ad37ec77bbba9f429a359b3502ee7cc53552b7
- Reports/android-lake-light-20261221/restore.ps1  7126e4b0b9eda14f19f81f1758402a998e5e5d10f4e39aac7b48c5d5438bf15a
- Reports/android-lake-light-20261221/run.ps1  a4296205daba2156cd50e7ba4c8ebabec49e225995328ea6d46d0153969c776e
- Reports/android-lake-light-20261221/split.ps1  71610d4c60c1ffd8162d58264863fe47e2aa33784495b35e317c092d6e7f9fcf
- Reports/android-lake-light-20261221/verify.py  14bf5864c927a94e79496ac08e41b6ac152a37e5c17ebdf5e7e452b6a5140c52
- Reports/android-lake-light-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
