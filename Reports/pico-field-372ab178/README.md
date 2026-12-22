# PICO 实物联测记录

只适用于 [660705fa 测试包](../android-release-1f890086/README.md)，应用源码 1f890086287061bc3df577945b7ef24741c95561。未含其后发现模式的候选按钮、置信度和错误撤选改动。核对包版本后，在电脑浏览器打开 [field.html](field.html)，连接 PC YOLO 测实物。仅测动画时仍用原 PICO-660705fa.html。页面不上传，关闭前导出 JSON，限组内保存。

从此目录执行 python -B validate.py 回执文件路径。它核对版本和记录格式，按结果列出项目编号。版本来自表格，无法证明实际安装版本。自报需结合录屏、识别日志与[同帧核对](../entry-evidence-a24d14bc/README.md)人工复查。

2026-12-22T15:43:22.020687+08:00 基线 372ab1787a2df4658283b7dc8a6ba9972e7ae7a6。本地 PICO-660705fa-field.zip 保留原包 4 项字节，新增 field.html。仅提交表格、检查程序和[摘要](checks.json)，压缩包 SHA256 为 ecdbd048c2e29b38f288603b7055300400d7859608841e1205bf1335d5a980c3。Windows 上 python -B test.py 用独立的无头 Edge 模拟两项回执，检查七种错误输入。测试拦截下载，核对导出内容，未实测文件保存和头显。
