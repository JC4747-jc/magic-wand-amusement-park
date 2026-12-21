# 树木重选 · Android 验证包

2026-12-21，源 mr/jc 86452f3a38566e37e8db4716df66ae49789fb574。对照[上一版](../android-bloom-20261221/README.md) 1858 项输入，只有 ParkController.cs 变化。与[跳变测试](../tree-jump-20261221/README.md)修复后哈希一致。

本机 android-tree-jump-20261221-r14/AllScenesValidation.apk，80,026,944 字节，SHA256 ac05a9760ee1a164de2e02519305d098d4719d0a6c0b6e7bdca4610539c01c3f，包名 com.yn.picmagicmr.validation。Git 保存脚本、输入摘要和报告。复核需要本机构建缓存及日志，重建需使用新目录并重新绑定任务图和产物。

- r1 完成[六项预检](preflight.json)。r4 [原生编译](native.json)核对 ParkController_Observe 的 0.45 米判断、清除选择、等待松手和取消高亮。r8 生成类型数据库。r14 仅两处临时编辑器调用复用 r1 预检，检查输入后打包。隔离工程恢复并校验 1840 项。打包可用内存采样最低 3.477 GiB，磁盘增长采样最大 151 MiB。
- [包检查](acceptance.json)核对签名 v2、CRC、zipalign、15 个场景顺序、474 项导出数据和 16 个 ARM64 库。仅 libil2cpp.so 变化，Build ID 与预编译相符。旧脚本预期元数据变化导致首次断言失败。控制流更新没有新增成员，已改为校验元数据逐字节相同。共有数据仅 boot.config、globalgamemanagers、unity_app_guid 变化。湖景与水母着色器字节一致，沿用上次变体解析。
- ADB 未列出设备。未安装或验证 PICO，生产树权重和真实双近树交互仍待验。

## SHA256

- Reports/android-tree-jump-20261221/AllScenesValidationBuild.cs.stage  494f4dfa2dcc5cc1821ddb984583aa377418ba402ade8516b9a6752adb193584
- Reports/android-tree-jump-20261221/ResourceBoundedAndroidBuild.cs.stage  7d373932134eda331129f744144e0ec83bfda2f269a1aa15a8928de640ae46c1
- Reports/android-tree-jump-20261221/acceptance.json  ae6b299462a31154d4ab0ac0ff2d42501fff5b60944356511b01bf29278cca40
- Reports/android-tree-jump-20261221/android-tree-jump-20261221-r14/apk-source-assets.json  62c51277d4ebf11178bf5d67b0062a5dee6cd2c077933f074016d96cbbb03477
- Reports/android-tree-jump-20261221/android-tree-jump-20261221-r14/apk-structure.json  aaeddb7e2fead58cf6ef2a5535a54bfed75ba7cbc2c244ba9c71eadfdede93af
- Reports/android-tree-jump-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-tree-jump-20261221/candidate-input.json  7fa3b980b2bcf170315a26bdd5eb708e8c3a7ecf36ded770fe3908d3d7322e2b
- Reports/android-tree-jump-20261221/check_preflight.py  3a0b4c8c702c5d92b4e91f5b01fe1a08dcd7add8129e67a406c8426a28c47b67
- Reports/android-tree-jump-20261221/database.ps1  a2ca609a8f7f2e229de86dd2662f4c496c2b829a4fd4774103154e8c27bea5a0
- Reports/android-tree-jump-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-tree-jump-20261221/native.json  b141f1ccd551c8e1b5d6a5598ffb7e034786037ec63f1038691a6a6759a30eaf
- Reports/android-tree-jump-20261221/native_check.py  9f0a5723203b51be288123980bd6362423e844468f119081416661a4fb4f6a75
- Reports/android-tree-jump-20261221/preflight.json  ab50f322edec5229e3adacbe1f8d471a4fbff3069b3c947e17a13257204fcbef
- Reports/android-tree-jump-20261221/repack.ps1  08101d626d409d4fe1ff81e747a7a0073137d456e5a05e023b0afc8666204f5e
- Reports/android-tree-jump-20261221/restore.ps1  69d5622f798202fc4b3ab3bc17830e78688f4feb6d753aa99f9c561af59d4bd8
- Reports/android-tree-jump-20261221/run.ps1  9d25337bd3f1afbdfc8dc43c8e4b15ade912d4fd045ab305976b0858eaf909be
- Reports/android-tree-jump-20261221/split.ps1  12ef2862d6fcdf4b0de4a2e77a7fc4de02dcb8b84f05fb262e5f29e1f52c7c76
- Reports/android-tree-jump-20261221/verify.py  ea17979687b52fe364a204fb51a9c41f02d96e3f36ba1c16cc16e1def418ab53
- Reports/android-tree-jump-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
