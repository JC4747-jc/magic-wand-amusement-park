# 植物交互与卡牌动画 · Android 验证包

源 mr/jc 77b1b5ac33c78bb43db2b5c987efd24c45819ab6。相对 3c8af181 的 1858 项 Unity 构建输入，仅更新 CaptureTo2D、ParkActor、ParkActor.NaturalPlants。[卡牌](../capture-canvas-20261221/README.md)和[开花避让](../plant-bloom-20261221/README.md)已在编辑器分场景验证。

## Android

本机 android-bloom-20261221-r14/AllScenesValidation.apk 共 80,026,280 字节，SHA256 3f892caba15e936b788f510c2371142c005647f16e668fbb950e05f4bca423b5。包名 com.yn.picmagicmr.validation。仓库保存检查材料，APK 保留在本地。

1. r1 生成任务图并完成[六项预检](preflight.json)。PerformanceTestRunInfo 等自动生成项导致首次还原核对和拆分启动失败，restore.ps1 保存生成文件并复原 XR 文件后按哈希核对全部 1840 项。
2. r4 单工编译，检查 [IL2CPP 生成代码](native.json)中的三次方缩放、花瓣投影及姿态更新顺序。r8 生成类型数据库。r14 两处临时编辑器调用复用 r1 预检，逐项核对其余输入，完整打包最低可用内存采样 3.351 GiB，磁盘净增长采样最大 152 MiB。
3. [包检查](acceptance.json)核对签名 v2、CRC、zipalign、15 场景顺序、474 个导出数据项和 16 个 ARM64 库。仅 libil2cpp.so 变化，包内 Build ID 与预编译一致，新增开花字段和方法可见。共有数据中 4 项变化。湖景和水母着色器字节相同，沿用上次变体解析。复核依赖本机原始构建日志与缓存，重建需另设批次、更新任务图及产物哈希。

## 编辑器主入口

![主相机及粒子花特写](../plant-bloom-live-20261221/r1.png)

[实测记录](../plant-bloom-live-20261221/r1-trace.txt)及[输入与输出指纹](../plant-bloom-live-20261221/r1-checks.json)。以既有 plant-touch 单工启动器运行 live.py plant r1，随后 verify.py plant r1。固定公开双目图，模拟头手，BridgeStereoFusion 进入 ParkPlant，经原发送器与 TCP 到 CPU YOLO。175 条回包中两盆 ID 稳定，右盆常规与粒子花两套 A/B/C/D 共八次，断流失追后 3 条确认恢复同一实例，B 再次触发语音。触碰位移 314 点，2048 点重聚。已看总览。最长记录手采样间隔 105.62 ms，出现在回复 6 附近。最低采样可用内存 3.426 GiB。1858 项加 6 个编辑器文件核对通过，1840 项还原。

ADB 未发现设备。此次未安装，未验动态实拍、真实手势、头显透视或真机帧率。额外 Bloom 操作仍以独立场景记录为准。

## SHA256

- Reports/android-bloom-20261221/run.ps1  03e1565132ec0edea8c2e08e59e78056ef2bcd0e2b2ad240c9d58144d331e49c
- Reports/android-bloom-20261221/restore.ps1  2f8dd0a7cfe310dd0f703e622f5374110817c441017460ba62f32a8466842d7a
- Reports/android-bloom-20261221/check_preflight.py  3a0b4c8c702c5d92b4e91f5b01fe1a08dcd7add8129e67a406c8426a28c47b67
- Reports/android-bloom-20261221/split.ps1  7c4afb5f79e9ca822320ff371485da9e0ada319a09c1bf61eecf5de83897d65d
- Reports/android-bloom-20261221/native_check.py  1b8362434d5d520b6c19ee71b07686542ebf569d710d0e177f6d412b41b8f9a4
- Reports/android-bloom-20261221/native.json  9e1756ad3e0014e77959fa96417a136239c2fb4a8a8ec4cd8f1045de4ba926ea
- Reports/android-bloom-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-bloom-20261221/database.ps1  dac187cc246c311eda34cc87ac0f4283a044aff59fb2437b77c085e53b1f22f5
- Reports/android-bloom-20261221/repack.ps1  2d67c0f05792eb19a46e913e7d6b08fdd7c9a10ab508f064c0a8aa2929ff005d
- Reports/android-bloom-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
- Reports/android-bloom-20261221/verify.py  550f557665cd2771510af08dac41789f83049af0c6d90793b901159e28b66383
- Reports/android-bloom-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-bloom-20261221/candidate-input.json  3c2288dc35734c81ddaf05409c8fdb57525f7b9d6335ebf32ca532cae7c08aef
- Reports/android-bloom-20261221/preflight.json  46bc76b2a8eb0f1c78b79427ef407d8ac494ce778fc9ca119b55a1149f0d6b91
- Reports/android-bloom-20261221/acceptance.json  e0512cfa473d67693ae9c6ddede9cb6c83bb2ed834bb39b5f6d4f5f1008597d6
- Reports/android-bloom-20261221/AllScenesValidationBuild.cs.stage  af201f4177eb9fa1f590565ade3278c48afc2c00b596dd3423015bbbd746d851
- Reports/android-bloom-20261221/ResourceBoundedAndroidBuild.cs.stage  79fd59f0b34473976ceb5266e14f4b33ee78e5c1f72d07cb0bb98ea6e12ea8d0
- Reports/android-bloom-20261221/android-bloom-20261221-r14/apk-source-assets.json  a601d4482ffed88ba57b90332ce8647117f32fa5870c5fa66f7d3d794e0bdeab
- Reports/android-bloom-20261221/android-bloom-20261221-r14/apk-structure.json  1139ad9399e288827224576ca549dece0421977a229e98a647329fe00321e8af
- Reports/plant-bloom-live-20261221/live.py  972ebe72a9ba5ea9fbc096a1a25a7c3b4897ebe56769a1f4feb1ba82a35eb347
- Reports/plant-bloom-live-20261221/run.ps1  cecb379aa8e0e9da41f6dd2e611fc4e68561d2d26074df8b038aed7aa5d03938
- Reports/plant-bloom-live-20261221/verify.py  6308059b05cc97d6eee1508ea8dcb895d5a52e76e986a69f8ee4297940fa3c2e
- Reports/plant-bloom-live-20261221/r1-checks.json  b740c2468649821524fca10adb8e2a6b017413b877bf136257b0f7c6d530aa90
- Reports/plant-bloom-live-20261221/r1-result.txt  918c35797194ddcd26c2f8ea97c831c9dc7a979a8f11402939e8bf65657f7285
- Reports/plant-bloom-live-20261221/r1-trace.txt  bed7bd4b9b3f0114b72ec2c1642fdf9b6f4958e25f50a5da824f9915f8d230e9
- Reports/plant-bloom-live-20261221/r1.png  eb81577665f66096dd926c614c204d979d63f1d818b61b7dafdea397d893e008
