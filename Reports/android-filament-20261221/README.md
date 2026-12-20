# Android 验证包 · 树木视野与水母流光

来源 9271fc644a9271dd5f2cf64edf22526f8426fffb。核对 1858 项输入。相对 2543d034a19001f970a39000cf3da44702cdd8ca 的运行时变化为 ParkSharedInterface.cs 与 NaturalJellyfish.shader。出租屋只用透视。隔离工程的恢复清单 before.json 和备份仅留本机，脚本依赖本机工具链、前次产物和对应目录。

r1 六项预检通过，编译触及 3 GiB 内存保护线。核对预检日志和输入后，隔离工程后续阶段跳过已通过的重复检查。r7 得到依赖图，编辑器生成类型库时内存不足。r4 离线原生构建，r8 单独重建类型库。r9 导出后进入 Gradle 时可用内存采样至 2.829 GiB，保护器停止 Unity。退出后离线 Gradle 成功，可用内存采样最低 5.323 GiB。没有 Unity 完整 BuildReport。

本机 android-filament-20261221-r9/AllScenesValidation.apk 共 80005584 字节，SHA256 b70750c4a1750ccd742f90e3d141a1580dca73a6368f4252b3a1c371134e9af4。verify.py 独立核对 com.yn.picmagicmr.validation、签名 v2、对齐、CRC、16 个 ARM64 库、原生 Build ID、474 个导出数据文件和 15 场景顺序，首场景 BridgeStereoFusion。包内含树木界面标记，15 项跟踪资源中仅水母着色器变化。ADB 未发现设备，未验 PICO 透视、真手和设备性能。仅提交验证材料，APK 留本机。

## SHA256

- Reports/android-filament-20261221/acceptance.json  69ded6e7c1c31307b06fc660c2795c52ccc83efcb2a80b9ae9daae1357cad039
- Reports/android-filament-20261221/AllScenesValidationBuild.cs.stage  b38e434f70550b46cc482ff734dbfb1b17d9ca3cc4ee39f65823bc246d46a6ff
- Reports/android-filament-20261221/candidate-input.json  8370045c166633249a12a2a5538e54290c7be43f67e16ff02f40f6e361532630
- Reports/android-filament-20261221/check_preflight.py  cf750e2c53ae3fa9a3b1117b9a8f379c991150784625b0be6bced131e15daad9
- Reports/android-filament-20261221/compile.ps1  7ca7132bf586dbd4ebc45dea1c757f97eee2d659da9339896c5530de047a9ef6
- Reports/android-filament-20261221/database.ps1  f6e1bec7228fb53fd1bdb4a93c09d8dd5a040ac9a0235ec14ca6a6e3276d30e2
- Reports/android-filament-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-filament-20261221/finish.ps1  113d05e8b44ce50a459bfdff053ec8980191d946af9b46a468ccc2b6a3a7ca8f
- Reports/android-filament-20261221/preflight.json  2243faf5853a590e53c871db148e238e169c1079abb77ca96053c01a8c8730fb
- Reports/android-filament-20261221/repack.ps1  3142e7cecc98aa49582b21e43e5e5558d4d5caae24ac7e8ac0c9a35b96bfe9df
- Reports/android-filament-20261221/ResourceBoundedAndroidBuild.cs.stage  ff2f120ad6f133961f0dbde71acc87b62c0db040b914bcca2ae7d9c7bfc54cd2
- Reports/android-filament-20261221/restore.ps1  5ba18119b0760716ce3a7edf033fb4a07091d82493cdd4eebecab95453a7afc4
- Reports/android-filament-20261221/run.ps1  ce15a5cef96b691be735b23e1d08ca8592cad11298e17ec497fb20ff30fe6081
- Reports/android-filament-20261221/split.ps1  492d9dab2bff0d0d2212cd0f7dc19349a6d7c506262e38e39bb36bc9b6e4873e
- Reports/android-filament-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
- Reports/android-filament-20261221/verify.py  b22b830da4d0e8fef10d635615c51e7d1ba6d5480951ba9a0be8bf2fd2027bea
