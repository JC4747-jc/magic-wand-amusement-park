# 植物触碰高光 Android 验证包

2026-12-21，源码 ed3483324a2963d1289cd4ad17549730367816c5。相对 android-anchor-20261221，1858 项输入只有 PointFlowerMorph.cs 变化，哈希与[植物回放](../plant-touch-20261221/README.md)一致。湖景特写取景属于编辑器检查，未列入运行时构建。APK 仅在本机 android-touch-20261221-r14/AllScenesValidation.apk，80,006,376 字节，SHA256 f34cc1854303877273c69a1f4a5bff3770d7e7a0e0c77054e954fd8107a7fa1a。

r1 通过场景、自然模型、共享交互、双目、F2G、房间透视预检并生成编译任务清单。编辑器生成 TypeDb-All.json 时发生托管内存异常。r4 单线程原生编译成功，等可用内存恢复后 r8 单独生成类型库。r14 复用同输入下已校验的预检记录，只替换两个编辑器构建入口中的预检调用，完整打包成功，最终日志未见内存异常。四阶段最低可用内存采样依次为 3.366、4.336、5.384、3.388 GiB。最终构建磁盘增长采样最大 151 MiB。隔离工程 1840 项输入已还原。

verify.py android-touch-20261221-r14 依赖本机中间产物及旧包。核对首场景 BridgeStereoFusion 共 15 场景，474 项导出文件，3881 项资源来源中 42 项必需项。签名 v2、CRC、对齐通过。IL2CPP Draw 方法包含青蓝、暖白分量和粒径增量，方法哈希与 r4 对应且区别于旧版。APK 中 ARM64 库的 Build ID 与原生目标匹配。两次 ADB 列表皆空，未安装或实测 PICO 透视与手势。

## SHA256

- Reports/android-touch-20261221/AllScenesValidationBuild.cs.stage  b5f29807aa00899e50a753d0320d09c87387f0ed16f9abbf507574ff382565e2
- Reports/android-touch-20261221/ResourceBoundedAndroidBuild.cs.stage  420b4e54594d73e0937ffd8d562320e23aaf1c45aa733621b1cc67e1b4bfedb8
- Reports/android-touch-20261221/acceptance.json  63997cf974a37356f96ee1d5c927d4c0d7f9913dd6a0cdab524f6ef3697595d3
- Reports/android-touch-20261221/candidate-input.json  e32b3dab320738e1c527f1001577c93c7584d66ddf9a15a2c3b4e95b971fb875
- Reports/android-touch-20261221/check_preflight.py  3a0b4c8c702c5d92b4e91f5b01fe1a08dcd7add8129e67a406c8426a28c47b67
- Reports/android-touch-20261221/database.ps1  3fcd961740ef932bb30621dd7e6c7e4b8cf3f7f2f1c00585121d7a5680120328
- Reports/android-touch-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-touch-20261221/preflight.json  5c7beb51ca2ef820711b1596f6af07c873cabdf174dcd082fdbce8c2fc64557d
- Reports/android-touch-20261221/repack.ps1  f4c62a17ec45411dc356ee98ca59dfd734738b5f1b24f23f77b76cb1c028605f
- Reports/android-touch-20261221/restore.ps1  3b3ff4388eac41e4103ce3365cc0247d89d7619a5d0f30291c9624b07573d391
- Reports/android-touch-20261221/run.ps1  a66093d05207d00b6f5619c8588b80e0aaf05c7182408c2c469e5437b04cb7e1
- Reports/android-touch-20261221/split.ps1  87a348b5e409131271124eac7728ae6403221c4aaf43748cd818a95aa9f87ea8
- Reports/android-touch-20261221/verify.py  61e0429e94729054dea5c7306b5178660f420fcde44c97024978bb2472ea78b2
- Reports/android-touch-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
- Reports/android-touch-20261221/android-touch-20261221-r14/apk-source-assets.json  1f44eab0e13fce4531ef2da2566486a41b5bc4ef612fa17251119c6751b8b29c
- Reports/android-touch-20261221/android-touch-20261221-r14/apk-structure.json  44defc722089b53165fee26e0bcb65cf734e146956ebc01206f725439468405e
