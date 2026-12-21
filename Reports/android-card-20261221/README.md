# 主入口与卡牌 Android 验证包

2026-12-21。源 mr/jc 43dd22eb18ac8f41f2fe0abd1321db89836d7938。1858 项输入与 Git 原始内容逐项一致。与 android-awake-20261221 相比仅改 CaptureTo2D.cs、BridgeStereoBuild.cs、BridgeStereoFusion.unity、SampleScene.unity。本机 android-card-20261221-r14/AllScenesValidation.apk，包名 com.yn.picmagicmr.validation，80,012,392 字节，SHA256 f0d0c0b9bbebf56a784567018d14e698b0082e0ac59a907340c66c05bbbba0ea。

## 实测与限制

- 首轮 r1 采样可用内存降至 2.96 GiB，3 GiB 保护生效。保留[停止记录](guard.json)。隔离工程恢复后将打包阶段已有的两次编辑器工作集释放用于预检。仅处理本任务 Unity，未降低资源门槛。r2 预检、r4 ARM64、r8 类型库、r14 打包串行通过。重试预检与打包最低采样可用内存 3.75、3.515 GiB。最终打包采样磁盘增长最大 151 MiB。检查 1840 项隔离文件已还原。
- 签名 v2、对齐、CRC、15 个场景且主入口首发，474 个导出文件与包内逐项相符，3881 个来源含 42 个必需项。按场景内 GameObject 名和 RectTransform 双向引用核实，主入口定位面板移至右下，SampleScene 背包偏移为 (-56,56)，卡牌为 256×256。原生库 Build ID 570a9f0d68ffe1e36247f19f0c209f4a1b22a20f 与独立编译一致。检查了生成代码中卡牌展开、背包中心、弧线、旋转及复位。核验器首次生成报告时遇到变量重名，修正后重新完整运行 verify.py android-card-20261221-r14 通过。详见[包内检查](acceptance.json)、[编译检查](native.json)。
- 脚本依赖本机隔离目录、预检日志和构建图哈希。打包沿用两处编辑器预检结果，运行输入未替换。ADB 未列出设备，未安装。[入口对比](../scene-cycle-20261221/README.md)和[卡牌预览](../capture-arc-20261221/README.md)为桌面证据。PICO 双眼画面、真实识别与手势、AR 采集及性能仍待验。

## SHA256

- Reports/android-card-20261221/acceptance.json  1bdf3112e360f7245a341af53358edbe0674dc241a739d829f116640d3f6cf30
- Reports/android-card-20261221/AllScenesValidationBuild.cs.stage  ef5d9a4b4c68d3e27e478ba3ae1e69ee0b005ee2c0b34f7ab6558e2bc8001137
- Reports/android-card-20261221/before.json  35709960236b2ebc8a9d171e24792be272fc5be351a1d0d2e0f354ebc9c641f9
- Reports/android-card-20261221/candidate-input.json  14221c1ece3536d153ee114442e95311b6aab3e50d5b339a26eef18ab567b35e
- Reports/android-card-20261221/check_preflight.py  c70d134d1141f357a89dfbcef8de1c8a41ca18d15c81b334445007973638d158
- Reports/android-card-20261221/database.ps1  eb8c12c97d638835e5c675e6781fb779169d33529488a98979792d9c1ec44797
- Reports/android-card-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-card-20261221/guard.json  c40bbe94c71f637808a9a0a7fbfbe88428772883d59d0fe8e505913c5b0d2990
- Reports/android-card-20261221/native_check.py  2a111e00e82bd0bbcd783d7e1397e47b673074d01a31b17d7733fbbd90bc64cb
- Reports/android-card-20261221/native.json  9de172a02d68f78abb25827a88660ab189cc47aade57055624434ad65073b5dd
- Reports/android-card-20261221/preflight.json  fbcb10efd4dd9c5e8cb93a299ce4d494b06c953756010c86925743472ceb93f1
- Reports/android-card-20261221/repack.ps1  474cb8ee014ff7aa4a66c350f738fcc1a8835ea67e1693a58e9e5266e80f66fa
- Reports/android-card-20261221/ResourceBoundedAndroidBuild.cs.stage  0f072ded259cc454bd72fe3447ea3e942911b8e8c23d329accef746dd2cf4759
- Reports/android-card-20261221/restore.ps1  23bcacc0cab3dfbb106007299f0461174098ec5327f9c652f0fc95037e130d60
- Reports/android-card-20261221/run.ps1  40d3200bd6313cd5aaace342e96d55b92afc9f53ad6a573e1e50b05af12750bd
- Reports/android-card-20261221/split.ps1  c766d2f0f0e6b10188037b345f2526ae42db2d43cea6f06ac3b4dedbb74d39fa
- Reports/android-card-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
- Reports/android-card-20261221/verify.py  9f57bd50c7524e83cc6fcf8a00f55a64401a297d766ba20aca3f604093b5a325
