# Android 水母灯验证包
2026-12-21，基于 mr/jc 0487f7777e89d05bcab88dd930d7568775aa92f6，预检测试修正 90b977760eceafe1e861cfc6164308ca5c6ac0ca。相对 android-pet 新增水母着色器和 ParkActor 的变化，另修正 ParkRegressionChecks 对停止时缩放集合的旧假设，保留糖果池集合断言，增加灯尺寸和停后隐藏检查。1860 个输入与 Git 一致，12 个回放检查相关文件不在构建清单中。

本地 android-jelly-20261221-r14/AllScenesValidation.apk，SHA256 39817bbb745b91e2bd4e35953750ae6ce3dfc9ed36092abdf545bb405f2f5d55。转交用 PICO-39817bbb.zip SHA256 e96c1a985f3d61afe8db25b39bb3568cf26ec6220cda3f0b2fae7c611f39c4b3，已核 CRC 和内含 APK，见 PICO.txt。仅提交测试、说明和验证证据。ADB 无设备，真实手势、双眼透视、YOLO 与盲审待验。

Unity 6000.0.33f1 单工，r3 糖果池旧断言失败，r4 通过六项预检并生成 DAG，r6 编译 ARM64，r8 内存门槛拦下，r9 回收启动器自身工作集后完成类型库，r14 复用预检 B965C733A391，改两项 Editor 入口，恢复 1840 文件。依次运行 run、restore、split、database、repack、restore，重跑需独立目录和新哈希。verify.py android-jelly-20261221-r14 依赖本地包、旧包和导出。r14 采样最低可用 3.627 GiB。15 场景首个 BridgeStereoFusion，474 导出项、签名、对齐、CRC、湖景像素与水母单目和多视图代码已检。仅 libil2cpp.so 改变，30 方法体未变，新增核查停止协程调用。初验沿用了上版元数据变化预期，实测全局元数据相同，已改为逐字节相等校验。
## SHA256
- PICO.txt 16dad1a28684f54848740a7945f81015ae24b6959a38e23bdadc709c2f8bfbfd
- acceptance.json b97aa4d20ddd73345d8076fa95f5482c584a86acaf01617e9782590280ce2fe9
- native.json a50bbf68d7f71f7d7cc4fcad3a02bf015e272897d24f92ba36ef01fe7dac31a5
- preflight.json c54948921f3f1596022f47e6fdee1671c9746e2ac71e7d5aec4601f2f85b6692
- candidate-input.json 2ee8e114e78ccf3f331e9fb83cedd66075e4977115e85cf513abdedd1d189fd4
- check_preflight.py 4d18b036858b5c11315c87e5a4ab4d655feb5512c28df670032f15cc8e4fa4d2
- database.ps1 8c95d124d957e82cab0e272877272c3fbe54fa21759f80b8ce2000aecf8147b8
- db.ps1 f8ed7ff310e1e93501b59094a9330d112b169c8e40f4a1cc44e6297494903554
- native_check.py c94807182eacd7cbdcc6eaafecdc9df243ff5d2b9604b3705cc77fd1536d6742
- repack.ps1 faeedcbbe96751fd3f20924958cb9b7393e458d47341fa6f7e28812577222b95
- restore.ps1 4412eaa9eb99f9e9a733776741d8ac11875ba36cc2ae00b0118f8aaaa7c5aeec
- run.ps1 123e35f0c8e50c0f62262529c466ee8113d41d5e47342d90b613d07002e6d8d2
- split.ps1 07dc0e1d3d4f8934d74e30ee9f78e2e9d3009c8c87c158311123cc235ad0620a
- variants.py 9d3dc232cd6a3f061b9b25b23e4cb4c81c15365ab0e31057731515523a7da08b
- verify.py bd07c7b62a31f5cabd1181dc05be3fe40336f4f7a0ec8ee40fe7d0a2de83ce9b
- verify_inputs.py b03bafd620012cd5e6f03fe1ea9c5e8f3f7fb6bae5700f0e3d94341e26b3a47a
- AllScenesValidationBuild.cs.stage bb41924b5b94b50e75d2fd5af06036104752cffdc6aa9faa08da2cac46e7626c
- ResourceBoundedAndroidBuild.cs.stage 159bebef90b0842d00ced9abb057c569c1a97ec65eea7ef04b6cc234880f6f3e
