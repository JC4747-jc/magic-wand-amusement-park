# 2026-12-22 虚拟盆栽近手施法 Android 验证

[Unity 近点回归](../plant-reach-20261222/README.md)与[双盆回放](../plant-reach-live-20261222/warm-checks.json)分别覆盖虚拟和识别路径。虚拟盆栽保持远处显示，施法半径仍为 20 厘米。食指动作映射至花冠。真实识别沿用物体位置。回放含模拟手部输入。

构建沿用 79c5f09a4717a1fc395dfe1b5ba7ace69442a1e9 的生产基线，取 a9598aee41559b2459977acb0300919cfe740a47 中的四份已测试源码替换对应脚本。路径与原始字节见 candidate-input.json，SHA-256 为 2ba4cbe68efa31ff3debcaa0be848f4f2c97707248fa4d900fa8cb22a6555390。在本次发布提交上执行 `python Reports/android-plantreach-20261222/verify_inputs.py HEAD` 可直接核对 1860 项，额外 Editor 文件在清单外。构建脚本需要原机隔离工程、历史缓存和工具链。

r4 六项预检，r9 类型库，r16 ARM64 编译，r17 打包。各阶段最低可用内存采样中，预检 3.686 GiB，编译 4.791 GiB，打包 4.108 GiB。隔离工程还原核对 1840 项。详见 preflight.json、native.json 与 acceptance.json。

比对 83 个生成方法，新增 6 个，移除旧的 PlaceRoomPreviewCastPoint，既有方法中 Update 和 PreviewPanel 发生变化。缓存中有旧元数据，最终 APK 内元数据 SHA-256 为 04f7cbbea5e652f1a5cbe479c16c5139d544c5e75fedd9cad90c26aaf7300825，核实新方法标志和旧名移除。检查了 ARM64 代码段和 Build ID、16 个库、474 项导出、15 个场景清单、三种着色器变体、CRC、对齐和 v2 签名。

- acceptance.json SHA-256 为 45f7a65891c9b5913c932079914ce111f91f633bc0222bb8994a0e6d449b84ad
- 本机 android-plantreach-20261222-r17/AllScenesValidation.apk SHA-256 为 0b5dac34b142dc593ca55f576f2af83a997e6f9ecbf4ccbbc6fc39594ecd7d22
- 本机 PICO-0b5dac34.zip SHA-256 为 55a8a3b12cf977899d63573d435ef284e0851714c2e0e599fb1ad95056deba83

压缩包内有 APK、[快测步骤](PICO.txt)与参考图和对照页。二进制包未提交。待 PICO 实测近点定位、拨动回位、出租屋透视和水母生命周期。真实双目定位、手势及独立盲审仍待验。
