# 花朵、阵风和暗柳 Android 包检查

2026-12-20 02:00 +08。来源 mr/jc c96abf5fd0c0fafd24b4f0f3e11eff10d842fdfd，Unity 6000.0.33f1。仅本地 android-gust-20261220-r3/AllScenesValidation.apk 共 79,982,384 字节，SHA256 ed8dde7faeab82768c1752b813b419530a2facfcdd2766f607896779212084f8。验证包 com.yn.picmagicmr.validation。ADB 空，未安装，未验 PICO 透视、双眼、手势、YOLO 或帧率。

- 仓库根目录运行 python Reports/android-gust-20261220/verify_inputs.py c96abf5f 核对 1858 项 Git 输入。相对 557f2fe5 变动 3 项，另有编辑器检查变动未入包。
- 独立工程依次运行 run、split、repack，使用 -Build -Run 和 checkoutBase 对应的 -Checkout。r1 在生成 DAG 后按设计退出，核对 XR 暂存和设置差异后用 restore 恢复。r2 单独完成原生目标，r3 保留旧缓存后重新打包并恢复 4 行预载设置。三个阶段最低可用内存采样分别为 3.297、3.447、3.506 GiB。采样不代表连续峰值。
- 本机 verify.py android-gust-20261220-r3 依赖三阶段日志、原生生成文件和上一版 APK。before.json 与 android-style-20261219 同内容，原工程 1840 项逐字节摘要及集合恢复。15 场景顺序与入口 BridgeStereoFusion、16 个 ARM64 库、签名、CRC 和对齐通过。
- 对比上版，15 项 GUID 中仅 NaturalTreeLeaves.shader 包内字节变化。元数据新增 autumnGust，指尖字段在上版已存在。生成 C++ 的 PointFlowerMorph.Draw 有 SmoothStep，Step 有 motion 与 MoveTowards，libil2cpp.so 摘要变化。上述证据只验证构建，视觉检查见 flower-motion、flower-brush、gust-spiral、willow-view 各 20261220 报告。

## SHA256

- Reports/android-gust-20261220/candidate-input.json  67eebceaed5786903d3e54538eb7fa9e361caaf889921fe418ccb4c7e7b61eff
- Reports/android-gust-20261220/run.ps1  d4cd73719f8db3c0b3ed7e4cf257c04b8cda9a05c5fe1a1501531154a921ff82
- Reports/android-gust-20261220/restore.ps1  b5d14e684af19edc39cf5d53abf9dd59801cfc43a229325f3cb8ed8d70ad3464
- Reports/android-gust-20261220/split.ps1  7fa4e53e6e18f5b2bab36b3c8d79af31cfe7870a2ba49e62b0672cac00a4260e
- Reports/android-gust-20261220/repack.ps1  704b27450f0f6671f9f7edbceb27012615c354ffb4e8f3f062f1de405e4e0fc8
- Reports/android-gust-20261220/verify_inputs.py  39d835b1f121226b9f2e86f62bbb67baf80ac373779ede6a9a9c785bc8a9d6a3
- Reports/android-gust-20261220/verify.py  15513f1415540078d4bb8b7630aada90af17f261155630960925247e58d5d655
- Reports/android-gust-20261220/acceptance.json  ce7bae1770b5d672b10c42d02ee2d94721b3a1fa064d4042485a531b0d4b160c
