# 双目匹配器 · Android 验证包 ec5a4d74

2026-12-22 +08，源码 ff384e3fc1b1d8c09e0071d0871a2e932890d4c9。与 0b8dfaa4 相比，生产变更仅 StereoPatchMatcher.cs。原场景回放见 [匹配器接入](../stereo-scratch-20261221/README.md)。本地快测包内含 [操作说明](PICO.txt) 及 room-aim-20261221 的三张编辑器参考图。Virtual test 可以测试手势和动画，真实定位另需头显与 PC 检测服务。

## 已核对

- 1860 项 Git 输入逐项一致。清单外六个编辑器测试脚本和 meta 未入包。r4 六项构建前检查通过。r16 原生编译，r9 类型库，r17 复用前置检查记录，两个编辑器打包入口按日志标记核验。已复核 1840 项基线文件恢复。
- verify.py 对 android-stereo-20261222-r17 通过。签名、CRC、15 场景、474 项 Data 导出、16 个库及三类着色器通过。相对旧包仅 libil2cpp.so 发生原生库变动。比对未剥离目标与包内 ARM64 的 Build ID 和 .text。38 个既有生成方法体摘要不变，另外检查 7 个匹配器相关方法，包含线程缓存初始化、滑动列和、反查、支持度和中值。包内元数据新增 threadScratch、rightSums、InsufficientMatches。
- 可用内存最低采样值为 r4 的 3.798 GiB、r16 的 4.574 GiB 和 r17 的 3.859 GiB。r17 磁盘增长最大采样值 153 MiB。日志仍报 PICO SDK ControllerWithHand 左右手预制体缺少脚本。未验证 PICO 运行、实际手势、透视显示或实时 YOLO。
- 本地验证依赖旧包、构建机输入与导出目录。ZIP 内五个文件均通过 CRC 及原文件哈希比对。安装包与压缩包仅保存在本地。

## SHA-256

- AllScenesValidation.apk `ec5a4d7419555fa85f5196d41ae51871d1ba7ce9ecb39c25efbb4addd2ca2660`
- PICO-ec5a4d74.zip `2a0b9f2fec2bdef715c3e546a6f00802e3bbca88094c3b3e03206d0dad58c4c3`
- PICO.txt `30e987b60dc63ec3bde423e8466a48bcc3a18f50437e1fe279dbfe8ba1ba23da`
- acceptance.json `d74af131d9deada0e9ef25f2ef1a1b4d702ebe0e9651e3a875fbe51b2edb9514`
- native.json `024d7ff1ca10e8dbc3bba768854424f83c3cb029d4f83f483ec445aec056d683`
- preflight.json `ee7bf97d072609b54b65f0e0c038a668d329af9e1804c800a250a22f748fdfc3`
- candidate-input.json `f95bb500b55e34c19e9b88de0ead910e2b6939c1e4d4da27acb1b15aa9cd224c`
- check_preflight.py `4d18b036858b5c11315c87e5a4ab4d655feb5512c28df670032f15cc8e4fa4d2`
- database.ps1 `1448b162b484c3328164f35e00f43bf0062cda021fb745f14400f6726fecd7c5`
- db.ps1 `f8ed7ff310e1e93501b59094a9330d112b169c8e40f4a1cc44e6297494903554`
- native_check.py `e13149218498364d1a2f97ae4a8a4bd37eb55631f35be5e54a1cbcf4dbead59f`
- repack.ps1 `d7981b9e437668d14069aab27ec0e82fdf6a6b57eeabcc8778343f97da81ee51`
- restore.ps1 `4a5d79b5a3683b1992da94ebfa9a154b6b9983794810e36a15bef140813f7686`
- run.ps1 `d9f1b5dff120a9a4623c8971497594b2cbfd8f6a6c53e92957a77cf6fbd13042`
- split.ps1 `44b5c04dd42aa64d64fcda2af74a795a1633842fe07035cfde3be9ee498f3c3c`
- variants.py `9d3dc232cd6a3f061b9b25b23e4cb4c81c15365ab0e31057731515523a7da08b`
- verify.py `59f9736a61e4a02c038ede23c14fb61623235f3edeeba3608ed3b9f2ed7553d9`
- verify_inputs.py `b03bafd620012cd5e6f03fe1ea9c5e8f3f7fb6bae5700f0e3d94341e26b3a47a`
- AllScenesValidationBuild.cs.stage `fd4946a5f2d374d13ede06bf66976d2c1a5a97f27f593edf8ef6c988a518e954`
- ResourceBoundedAndroidBuild.cs.stage `e0ab846d5289434b02269e4bef7876497e4ff7b678c8dae59e939cab813b2b2a`
