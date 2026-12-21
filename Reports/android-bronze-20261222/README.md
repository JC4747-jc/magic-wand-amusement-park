# 青铜兽 Android 测试包 70226728

源码 mr/jc 1e7a85c7e78738ab4e0d6765cd6d1be3d6c0e775，上一版 7773b5fa。仅 FullBodyBronzeBeast.Geometry.cs 变更，保留旧版场景、手势和石像空语音引用。[调整前后对照](../bronze-light-7773b5fa/README.md) · [下载后操作](START.txt) · [安装说明](PICO.txt) · [离线表](PICO-70226728.html)

本机 PICO-70226728-kit.zip，SHA256 54c4ea27f1727ba24dac033ffbf68a10277728719412336fa81846214ccdb899。APK SHA256 702267284a82fbb0467b84fe8519d0efc1cc335b862a4abb9a489fc39fccc39a。仓库不含 APK、ZIP 和试听录音。

- [预检](preflight.json) 对照 Git 1860 个输入。r4 完成六项标记，r9 与 r18 分别准备类型数据库和原生库，r17 仅在两个编辑器入口复用相同输入的检查。按备份恢复了 Unity 移动的 XR 文件、生成的测试记录与工程设置，复核 1840 项。脚本使用 UTF-8 读取中文源码，避免默认 GBK 读取失败。
- [封包](acceptance.json) 验证 15 个场景，BridgeStereoFusion 排首位，40 项必需资源、474 个导出文件、签名、对齐、CRC 均通过。[原生检查](native.json) 比对 ARM64 代码段，核对生成代码的四组色值与金属度，84 个既有回归方法体不变。卷轴所在资源和全局元数据与旧包一致。
- [离线包](kit.json) 核对四项内容和 CRC。28 项历史动作截图与四项花园对照保留原来源，新版增加铜兽原色与伸展图。模拟导出和拒绝旧版回执通过。依赖原始隔离工程和日志，验包用 verify.py android-bronze-20261222-r17，整理与核对离线包用 kit.py。
- 尚无本版 PICO 反馈，真实取流、识别、手势、透视和佩戴体验待验。打火机暂停。
