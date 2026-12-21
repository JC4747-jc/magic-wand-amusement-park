# PICO 831e1831 测试记录

下载 [离线记录表](PICO-831e1831.html) 后在电脑浏览器打开。按[安装和手势说明](../android-bud-20261222/PICO.txt)在头显操作。建议先试四季树横挥和柳枝回弹，填写设备型号、系统和录屏时间点。未试项目保持未测，关闭前导出 JSON。

本地 PICO-831e1831-kit.zip SHA256 e897621120237344430e9f818a53a4a76340659e731912e2609a27b9b0b3f8db，已核对 APK、说明和记录表，压缩包未上传。APK SHA256 831e18313a95dd3e59367c78dffa489271774d2ba7c9c1b9d0645477cdd99ca7，源码 mr/jc 6b07159fe0bdabe4acb0718b0fea87e3194b82eb，已核对 1860 项构建输入。

[总览](overview.png) 已查看。27 项使用[双风格测试](../tree-bud-25b607c5/README.md)的模拟画面。四季树取最后一轮动漫风，C 为第四次横挥。打人柳 A 单独沿用[上轮暗色参考](../tree-color-25b607c5/README.md)，B 至 D 为自然风。出租屋和石像附图为历史参考。打火机四项暂停。

build_sheet.py 生成页面，verify_review.py 核对图表，node test_export.cjs 加 Python 路径执行模拟导出与七组异常回传测试。使用 python validate_return.py 文件名.json 检查回传格式。版本字段来自页面，无法证明设备实际安装版本。尚未收到本版 PICO 结果，真实 YOLO、手势和透视仍待验证。
