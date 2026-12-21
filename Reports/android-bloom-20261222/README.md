# 双层粒子花 · Android 验证包 82e9992f

2026-12-22 +08。基于 ed89c29d5b3030deb722af9201044e3b34807ff0，替换 PointFlowerMorph.cs 为同目录的 .txt，SHA-256 为 5970024dc8caffbcc7229fa106cbe4b641266660969d1334a4ec9986fb22f5a5。与 [Unity 双目回放](../plant-bloom-20261222/README.md) 同一份候选。原始构建基线 d4208458，前版 APK 为 bcb2d723。可用 python Reports/android-bloom-20261222/verify_inputs.py HEAD 复核本次交付提交的 1860 个输入，清单外六组 Editor 测试和 meta 未打包。

r4 六项构建前检查通过。r16 单线程 ARM64 编译，r9 类型库，r17 复用同一批前检证据。verify.py 检查了两处构建入口替换、v2 签名、对齐、CRC、15 个场景、474 个数据文件、16 个原生库、三类着色器、ARM64 Build ID 与代码段。仅 libil2cpp.so 变化，元数据一致。旧版 30 个粒子花方法来自上次 native.json 已记录哈希的 MagicMR__4.cpp。与新版对比，仅 Initialize 方法体变化，另 48 个受检方法一致。验证后恢复 1840 个隔离工程文件。完整复查依赖本机日志、Gradle 导出和前版包。

- acceptance.json SHA-256 为 7b84012ff4152dea96f04d5d48de680d49ebc500cfefdbc563761f6c2d694f1d
- APK SHA-256 为 82e9992faa83206dbbddb1337f4152b59731323c34f9690ac8b0c7c1f02284ec
- 本地 PICO-82e9992f.zip SHA-256 为 6a399d9b65df1e58f6689ef277a24d7575eecfc9edd8834660dc59e3bbf61198，含 [测试说明](PICO.txt) 和离线对比

尚未在 PICO 上确认左右眼表现、手势可达性和真实定位。虚拟盆栽当前采用盆栽中心的 20 厘米判定，未采用出租屋的近手交互点。
