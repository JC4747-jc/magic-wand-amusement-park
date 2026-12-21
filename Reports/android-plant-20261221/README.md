# 植物语音与叶冠避让 Android 候选

2026-12-21。源 mr/jc 655678f18466ca9cba3b53e681c9c255be24425c。与 android-card-20261221 的 1858 个输入逐项比对，只有 ParkActor.NaturalPlants.cs 改变。包含[对白光条](../plant-voice-card-20261221/README.md)和[俯视避让](../plant-angles-20261221/README.md)。桌面效果见前述两份报告。

本机文件 android-plant-20261221-r14/AllScenesValidation.apk，com.yn.picmagicmr.validation，80,015,452 字节，SHA256 c9707039eeb096363b18fe8ea2e29b5ae744d326ebbf600dd6d8d8da74056f32。仅提交脚本与报告。ADB 设备列表为空，未安装，未完成 PICO 双眼、透视、实景识别、跟手及性能验收。

- [包内结果](acceptance.json)记录 v2 签名、对齐、CRC、15 场景及 BridgeStereoFusion 首发，474 个数据文件与导出一致，3881 项来源中核对 42 个必需项。保留主入口和背包卡片布局。对照旧包确认新增 plantCaptionAnchor、plantVoiceLine、plantPanelHeight、plantLineWidth。
- [原生检查](native.json)核对 BuildPlantDialogue 和 StepPlantDialogue 中的富文本、冠顶投影、视口反算、位置更新和语音光条缩放。打包的 ARM64 库 Build ID 46e8ec72fd8159b34e0576d6938c87c8aac5b584 与独立编译一致。
- r2 预检，r4 原生代码，r8 类型库，r14 打包依次通过。打包复用两处编辑器预检。预检和打包结束均用 restore.ps1 恢复 Unity 临时移动的 XR 文件与设置、移出测试输出，1840 项原始文件按哈希复核。r2 和 r14 采样最低可用内存分别为 3.591 和 3.305 GiB，最终打包采样最大磁盘增长 152 MiB。复核依赖当次本机日志与构建缓存，构建图哈希仅适用于本次产物。

## SHA256

- Reports/android-plant-20261221/acceptance.json  daa926cc14738e97beb19ec25014ec4592b44fcf53eaf8e0c537087b1522fa45
- Reports/android-plant-20261221/AllScenesValidationBuild.cs.stage  fec4f912d9a722f7184e111e9ee24a8d7e6c8ed0a9bb812c58856dd2ab056363
- Reports/android-plant-20261221/before.json  35709960236b2ebc8a9d171e24792be272fc5be351a1d0d2e0f354ebc9c641f9
- Reports/android-plant-20261221/candidate-input.json  009defc0d54afe913c262d3fbbd6510816b100ba4e4d9afbf23da8203483f0bc
- Reports/android-plant-20261221/check_preflight.py  c70d134d1141f357a89dfbcef8de1c8a41ca18d15c81b334445007973638d158
- Reports/android-plant-20261221/database.ps1  5b8de878a54c9a033ef175930a5496176e994c8bb6eb329f83bd9a6e4d3f57bd
- Reports/android-plant-20261221/db.ps1  81932013f165ed6f26da622cde3b2f91ba04c2eb7a3431aeef19c9291c047cb9
- Reports/android-plant-20261221/native_check.py  23340b1ec716d73d29c790d93217a1a25ffaa351cc0b8e6c6ebe5491dd9eb23d
- Reports/android-plant-20261221/native.json  431d77825745517bb6da035dff1b59ef3f61eca1f64b652f642fe3d76f9e4669
- Reports/android-plant-20261221/preflight.json  a377a1936fa8819c7911ea14e5a6d4e95999a9f712d2c74862eee65727bd1b34
- Reports/android-plant-20261221/repack.ps1  de6e0d2e2512c2c92b810075e6100413d0f4b6adfa63710e36bc47e62b2f9a35
- Reports/android-plant-20261221/ResourceBoundedAndroidBuild.cs.stage  6d8176f6f3390228dfa648796499aa5d632fcf881abcc4723c3c60b6e58085ea
- Reports/android-plant-20261221/restore.ps1  62f68aaa70dece4d51e21bee82a072b89b5b49a2e7d4c48408865090fd060b7c
- Reports/android-plant-20261221/run.ps1  090e9d3b98a1715e6ec357723c6ea99b5cb9a9b19d6b324bb4e1cb58f9f8ef0e
- Reports/android-plant-20261221/split.ps1  6b7934dce91fafc63ef3339588dcda9ca0de34b59e4655b1097c50dac174571b
- Reports/android-plant-20261221/verify_inputs.py  78a8b2954a5b9769c1fdc3054600c9d3b0de8a638155ce221e151394169c6bba
- Reports/android-plant-20261221/verify.py  18545e74569b461c10c1c366a03e0fca3089fe04a5381a2f04dd7e1992cc5e77
