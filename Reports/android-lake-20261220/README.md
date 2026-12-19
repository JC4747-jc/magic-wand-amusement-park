# Android 透视出租屋 · 湖景落点与水母召唤

2026-12-20 02:19 +08，来源 mr/jc 823e4798180fdc48d8ab21116d7bd4ade62ec6bd。Unity 6000.0.33f1，验证包 com.yn.picmagicmr.validation。本机 android-lake-20261220-r5/AllScenesValidation.apk，79,983,504 字节，SHA256 2751715dcad4b2a6b69a0f616473eb1e4a7c12155723bca9f63523d44faae7c3。未安装。ADB 空，暂未验 PICO、实时识别、双眼效果和帧率。桌面回放见 [水母](../room-surge-20261220/README.md) 和 [湖景](../lake-arrival-20261220/README.md)。

- 仓库根运行 python Reports/android-lake-20261220/verify_inputs.py 823e4798 可复核 1858 项 Git 输入。较 c96abf5f 包仅变更 NaturalJellyfish.shader 和 RoomPhotoTransfer.cs。编辑器对照脚本不入包。
- 保留原始执行脚本与结果。独立工程使用 checkoutBase、-Build -Run。r1 run 生成 DAG，r2 split 原生代码生成后 Tundra 返回 4 要求刷新，脚本退出。r3 repack 刷新 DAG 时剩余内存采样 2.429 GiB，3 GiB 保护终止。r4 native-refresh 依据新 DAG 独立编译链接 686 个依赖节点，r5 pack 复用成功链接结果并重建缓存，最低采样可用 3.367 GiB，磁盘增长采样最高 158 MiB。采样不代表连续峰值。后续如遇退出 4 应先按新 DAG 单独编译，避免同时运行编辑器和原生编译器。
- r1、r3、r5 核对差异后执行 restore，before.json 沿用 android-gust-20261220，本地 1840 项恢复。verify.py android-lake-20261220-r5 依赖本机各阶段记录、生成代码、原生库和上版 APK。15 个场景与 BridgeStereoFusion 入口、16 个 ARM64 库、签名、CRC、对齐通过。15 项资产 GUID 对照只有水母 shader 包内字节变化。RoomPhotoTransfer.Draw 生成代码有两处 LakePoint 调用及径向计算，原生库与包内库 GNU Build ID 均为 de17f2f5519129e9b57ce25b048102caa4605c53，旧包不同。

## SHA256

- Reports/android-lake-20261220/candidate-input.json  2530e10300a06efd99f94f85fba73da7b5a029f205229bd0ca6c3bf3c5f209eb
- Reports/android-lake-20261220/run.ps1  caeb598eb09dd3b4716780f4cd510b7417916f98f3a7d81edbf4c77540f7f8c4
- Reports/android-lake-20261220/split.ps1  841eb582e9be81981fd7660487cca1250f25f856691aaa36931d458050a97e1a
- Reports/android-lake-20261220/repack.ps1  73b8e44eefa5c8c57c916676970b7dda793b62940736001cfc3121d0f798b4ee
- Reports/android-lake-20261220/native-refresh.ps1  abd4e7f05d6e316705653c3ed88ae7f7b16768023cb380a1519364f49b21d524
- Reports/android-lake-20261220/pack.ps1  12006d387ccffc1e9759959975f057a79e90ef997825c8df2fba2e106f2986ce
- Reports/android-lake-20261220/restore.ps1  7bb17b3d12e4f4ad6d63e1410080474e440f9c6a1b60dae2417f74ebe67f9b2c
- Reports/android-lake-20261220/verify_inputs.py  39d835b1f121226b9f2e86f62bbb67baf80ac373779ede6a9a9c785bc8a9d6a3
- Reports/android-lake-20261220/verify.py  2d0a70aa5053e10e84d3901135d7de30131b8d6cb2528b3be94a224f246a0270
- Reports/android-lake-20261220/acceptance.json  74be386156ab1e3aece21ebff75766b8b28e928f853ca4622d896f0376a88a21
