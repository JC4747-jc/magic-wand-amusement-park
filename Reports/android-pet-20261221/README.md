# Android 宠物奖励与失追恢复验证包

2026-12-21 21:44 +08，来源 mr/jc 6dc80968f7cb38cb687ed71b9bd5db2122c4230d。与 android-tips-20261221 比较，1860 个 Unity 输入仅 ParkActor.cs 变化。另有 12 项编辑器回放文件在清单外。PC 服务独立运行。未更换模型。ADB 未列出设备，尚未验收 PICO 双目、透视、真实手势、生产识别或独立盲审。

本机 android-pet-20261221-r14/AllScenesValidation.apk，com.yn.picmagicmr.validation，80287132 字节，SHA256 b74004bdc8c3d790b842d90576686eb4ff61295ebac63713e43b1b68ca5f2857。v2 签名、CRC、对齐、BridgeStereoFusion 首场景和 15 个总场景、474 项导出通过。极光湖像素及水母单目和多视图代码与上包一致。16 库仅 libil2cpp.so 变化。新核对 SetTracked 渐入、Update 奖励相机、PosePetHeart 面向观察者，另 27 个方法体与 android-front 相同。初验将带符号库与精简库整文件比较失败。已分别固定哈希，核对 ELF ARM64 Build ID 和 .text 完全一致，包内库与 Gradle 导出逐字节一致。详见 native.json、acceptance.json。

使用 PowerShell 7.7 和 Unity 6000.0.33f1。初次 5.1 未启动 Unity。隔离 Checkout 下按 run.ps1、split.ps1、database.ps1、repack.ps1 顺序使用 -Checkout 指定原始检出目录并加 -Run -Build。r3 准备 DAG 和六项预检，须在 r3 后运行 restore.ps1 -RunId android-pet-20261221-r3 归档生成项，否则 split 会拒绝意外输入。r6 单工 ARM64 编译，r8 类型库，r14 仅两项 Editor 构建入口复用预检日志 A37465FAE001，运行时代码不变。r14 后同法恢复，1840 文件已核。根目录执行 python Reports/android-pet-20261221/verify.py android-pet-20261221-r14 依赖本机旧包、日志及导出。重跑构建需新输出目录。采样最低可用内存 3.986 GiB，采样最大磁盘增长约 620 MiB，r8 太短无采样。仅上传检查证据和脚本。

## SHA256
- run.ps1 7a77c034930c8491fee82a87820e2243f5da8171966a193ecb86937de4bda6a3
- restore.ps1 0a6dec96b7a2f0dfd1a5a66bc9c9bffcb506ac980fd7b03297838051c19a43b8
- split.ps1 629a2c362cc42cc0388b56939773214800a2d7d146c1ef906480f17f2b4e9863
- database.ps1 ba57e8f9d06df7ca5efe3f627567ec0ab92318d079987eb614e77705269c842a
- db.ps1 81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- repack.ps1 e47a88a1e2e0b28dd83390d15eeb0fadbc853c8a710024576d08ce91f2d05149
- verify.py 9052c9efb08528540e3ef9acac74d65ef58311c8b3858f6b8ea11fe78e3f216b
- verify_inputs.py b03bafd620012cd5e6f03fe1ea9c5e8f3f7fb6bae5700f0e3d94341e26b3a47a
- check_preflight.py 7b5655201a44474c936d45b8a59c0651b724d42d562104f5d459ee59a4c4e5cc
- native_check.py a3069b07a4e6f32c64cddc764c8d65e5a2997f31f6f7e03d3cffe0f851f607b4
- variants.py 5dcfb4a1f4971938a6f1ea495c0c03bfe4809dc1b998608d389f95e424590032
- AllScenesValidationBuild.cs.stage 7d2698ceae06f7c8ebaea0003a2faa92c67aad9686dd9962aed97ada0ceec79a
- ResourceBoundedAndroidBuild.cs.stage 4a4b29fee5912982bc128a69d2fa3b19f42f637a55e10f9505e74343f9b129a8
- candidate-input.json b409c7c2dd45a47d825ae5f22977ffaba97ff5784ad260d51ef67e10a03122db
- before.json 3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- preflight.json 79229e84d0cd58c8d5e5a2ba1899a0349a304d778e44806f1df7a877bb07e0d6
- native.json 8197ce5dbb83b534211f6d556606d0410628668b1ca7297593f7a602c2819ca4
- acceptance.json 2ad53337cae5eb02c3b90ce06e04f02535aadc79a2bef3b2d7fb17cbba9e3204
