# 石像动画 Android 验证包

2026-12-21，源 mr/jc 9bcaebbc673b9ec1637e0582e08263be9b04e640。与 android-plant-20261221 的 1858 项输入逐一核对，只有 NaturalStatueStretch.cs 和 FullBodyBronzeBeast.cs 改变。Unity 桌面画面见[人形手腕光迹](../statue-arc-20261221/README.md)、[回放复测](../bronze-camera-20261221/README.md)和[青铜兽提亮](../bronze-light-20261221/README.md)。

本机文件 android-statue-light-20261221-r14/AllScenesValidation.apk，包名 com.yn.picmagicmr.validation，80,011,708 字节，SHA256 2b28e2a0af654f025e16f1a5ca36f1711f6ade36bbed5db477f300553c76b7e0。只上传脚本、输入清单与报告。ADB 列表为空，未安装，PICO 双眼透视、实物识别、真人手势、性能及美术验收仍待完成。

- [预检](preflight.json)记录场景、模型、共用交互、双目、姿态和透视检查。r2 预检后，r4 编译原生库，r8 生成类型库，r14 复用已核对的两处编辑器检查。两处临时修改保存在 .stage 文件中，未修改生产入口。构建前后的隔离工程 1840 项哈希一致。r2 和 r14 最低采样可用内存分别为 3.850 和 3.346 GiB，r14 最大采样磁盘增长 154 MiB。r8 结束过快，无有效内存采样。
- [ARM64 核对](native.json)覆盖左右腕轨迹生成、局部坐标、线宽、伸展阶段三处着色及回位。编译和包内 Build ID 均为 32f7e7eb9e5b9abeb57af50e5d64a11170672eda。
- [包内核对](acceptance.json)通过 v2 签名、对齐、CRC、15 个场景和 BridgeStereoFusion 首发检查。474 个数据文件与导出一致，3881 项来源中核对 42 个必需项。相较旧包新增 LightStretch、SampleWristLights、WristLight、leftLight、rightLight。复核依赖本机构建日志和缓存，脚本内固定哈希仅适用于当次产物。

## SHA256

- Reports/android-statue-light-20261221/acceptance.json  d08255a011539522f8b34c9e82704dab0ded6f1bd3c1108e1b516234ab9f72dd
- Reports/android-statue-light-20261221/AllScenesValidationBuild.cs.stage  8a79356ad75fe5e640a11d83a3c65da4504b77f15d4bc55ac2f3ca55d44e1692
- Reports/android-statue-light-20261221/before.json  3247660e519cba214d85f8cb0c131c67f8748b26c77fae33f04d60ee002b7860
- Reports/android-statue-light-20261221/candidate-input.json  389862772cc93ff5dc591f383162a11813eb3909ace8939a6db560a58ff0236d
- Reports/android-statue-light-20261221/check_preflight.py  c70d134d1141f357a89dfbcef8de1c8a41ca18d15c81b334445007973638d158
- Reports/android-statue-light-20261221/database.ps1  f4222c78f72038854745cf97b56305dbedab879453ab5a175acb12561f88a46b
- Reports/android-statue-light-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-statue-light-20261221/native.json  2aad93c6fdb695ce5b129c1e672c5adb057faf23195a956e41ce3e2e4ab4541f
- Reports/android-statue-light-20261221/native_check.py  0858620859ecaa0341a2a3b342603aaac4d3eb9c5369a859a8429325a18cc142
- Reports/android-statue-light-20261221/preflight.json  a3ced2e25bc15f2cff2d6948196d51791b97ab7b2cb138145d96639c10ba717d
- Reports/android-statue-light-20261221/repack.ps1  6d45af2966690ea615dc0190e853be3de5f4d7356479ae698d6f3915f36b5ace
- Reports/android-statue-light-20261221/ResourceBoundedAndroidBuild.cs.stage  d6825ccc9f3fda3edec9110135d9eadb93fa9d4eacefca47186298a243ca0033
- Reports/android-statue-light-20261221/restore.ps1  703e5a61e50ffc76f5ac71bd2bf508419d64f108bd2765fce3eb26e1175aa6eb
- Reports/android-statue-light-20261221/run.ps1  509ffae23303b2b8f4d501fee8e57c73893867da428004cb6d89d29113b91848
- Reports/android-statue-light-20261221/split.ps1  2fad7caedd906eeb2ade18607a55dc60eac3f5caaaf4b67f69ff298feae2a46f
- Reports/android-statue-light-20261221/verify.py  c8654dc0d3972638830b680336cfcdd493c18ce796e8ca3ff50f2db70300bab2
- Reports/android-statue-light-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
