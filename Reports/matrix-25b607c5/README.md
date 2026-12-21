# PICO 测试表 · 25b607c5

[离线记录表](PICO-25b607c5.html) 可下载后用浏览器打开。先测出租屋，展开 D 项对比糖果下落、停止与四效同屏。记录结果和录屏时间点，未试的项目保持未测。关闭页面前点击导出。建议同时注明设备型号、系统和实际安装的包编号。

## 版本与证据

- 源码 mr/jc c6bfb29c16abcd1363cbcabf424d6fe92d51c912。APK SHA256 25b607c5fe72e02a905032468c7795a4cd4bd09a458ee55792a48f40acda17f1。核对 1860 项 Git 及构建输入，测试另加 2 个编辑器文件，1840 项隔离工程文件还原。包内原生代码检查见[打包报告](../android-rain-20261222/README.md)。
- 原始测试 2026-12-21T19:43:27.1560628Z，复用[偏移确认点复测](../rain-offset-7377ddd5/README.md)对应同一版脚本的 28 项触发和状态记录。本轮核对截图、触发时点和哈希，已看[总览](overview.png)。未重新启动 Unity。石像 D 另附四张前版展开图，单独计数。打火机四项暂停。
- 构建表格用 build_sheet.py，离线核对用 verify_review.py。node test_export.cjs 通过模拟 DOM 核对空表和部分填写后的导出，校验有效回传和七种异常输入，未在实际头显浏览器测试。
- 本地可运行 python validate_return.py 文件名.json 检查设备自报的格式、版本、重复项和未测项。版本字段由表格提供，无法证明设备确实安装了这版 APK。实物识别、透视和手势仍需单独查验。尚未收到真机记录。

校验记录 evidence.json SHA256 1997fce0567cea18fad93d0ff05aa6bd967fbbcec5a06c37b8c92c409c5da995。表格 SHA256 8d52ff2aaa676ca8852f71c32deb956142763616053db597e775c7653c8bc763。
