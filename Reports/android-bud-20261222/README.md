# 春芽与夜柳 Android 测试包 831e1831

源码基线 mr/jc efffc43e46c9d3d809281bdf1ed2cf08f65b1a20，构建清单 SHA256 8eed46ce7d6cd2d2fa22855cdcc191bdad7c2f2a945e78e6a96693c3f824dc7c。仅替换 ParkActor.NaturalTrees.cs 和 NaturalTreeLeaves.shader，哈希见 candidate-input.json。两项与[双风格回放](../tree-bud-25b607c5/README.md)一致。

APK SHA256 831e18313a95dd3e59367c78dffa489271774d2ba7c9c1b9d0645477cdd99ca7。本地 PICO-831e1831.zip SHA256 ba7a1cd84caf162339c905413c903d71cdff1cf46b110e0fa5dd6f7817527b8e，内含 APK 和[测试步骤](PICO.txt)，已核对解压内容，二进制未上传。请在头显测试春夏过渡、夜柳可读性、回弹和 Stop。虚拟目标不能验证实物识别与真实定位。

r4 六项编辑器预检，r18 单任务原生编译，r9 类型库，r17 复用预检标记打包。核对 1860 项源码输入和两份临时编辑器标记，15 场景、签名、Gradle 与包内 ARM64 代码、84 个既有方法和新增检查的季节函数。旧版对比中 15 个选定资源仅叶片着色器改变，四个前向片元的补光 RGB 通过 tree-natural-25b607c5/shader.py 校验。详见 acceptance.json 和 native.json。检查仅覆盖构建和静态包，PICO、现场 YOLO 与独立盲审待验。
