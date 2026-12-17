# 从 BridgeStereoFusion 采集六个场景

2026-12-18 +08，来源 mr/jc b9995448fe521d69f811a14eee3fcba17dbc278a，本机基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。本次只改采集工具，生产识别入口与 Unity 文件未修改。未连接头显，未验证 APK。

## USB 操作

1. 在头显从 BridgeStereoFusion 进入指定按钮。Room 先按 Confirm room。不要选 Auto、Replay 或 Virtual test。每次采集只用一个场景。点击后再开始监听，避免错误场景耗尽连接次数。
2. 设备开启 USB 调试并授权，用 adb devices -l 确认序列号，adb -s 序列号 reverse --list 检查现有转发。遇到已有 tcp:5005 映射会退出，不自动占用或删除。请在生产识别会话结束且端口空闲后使用。示例中的序列号替换成实际值，采集名和报告名每次换新。
3. 主场景和六个分场景均使用头显回环 5005。电脑先绑定 127.0.0.1:15055，随后临时建立反向转发，连接后仅收 JPEG，回包状态 CAPTURE_ONLY、零检测。实拍声明要求 v2，拒收无场景 v1 及不匹配的场景。编号 1–6 依次为 tree、bugs、statue、room、plant、pet。
4. 正常退出时仅移除本次创建且仍匹配的映射。强制停止、断线或 ADB 异常后需复查 reverse --list。ADB 按端口删除，采集时避免其他程序同时修改转发。未保存图像会报错。照片在本地，后续见[逐图标注](../picf-labels-20261218/README.md)。

```powershell
& ./Tools/run_picf_capture_bounded.ps1 -Capture -UsbSerial YOUR_SERIAL -Scene room -RunId room-usb-01 -ReportId room-usb-01
```

## 验证范围

本机与来源提交分别检查构建入口、菜单、接收器、发帧器、TCP 引用、场景序号、模拟开关和协议赋值。远端输入用 git show 预读后运行同一检查，首次在 ADB 模拟内调用 Git 被模拟拦截，改为测试前预读。输入哈希见两个 check.json。仅做静态检查，未执行 Unity。

Tools/test_picf_usb.py 两组通过。六轮真实本机 TCP 传输模拟 JPEG，逐轮拒绝 v1 和编号 7，正确场景保存一张，字节一致。模拟 ADB 校验已有路由保护、异常清理和映射改变后的保留。采集原有 21 测试、标注 3 组通过。启动器 SelfTest 三包两图通过，资源采样不代表峰值。没有新增实拍或改变训练标签。下一步需真实设备确认自动重连、场景编号、画面朝向与退出清理。

## SHA256

- Tools/capture_picf_dataset.py  e5abb1a316bc398d59ff7deab1e59d52b63e17b11ab274956c5c8f6803c737d7
- Tools/run_picf_capture_bounded.ps1  2bc189e0b8bdb15eefc98bb369e064578511f8fa484153fccd5e961c7c98d840
- Tools/test_picf_usb.py  b72be6f2d33f3ed3a1ffa2eaf129e7463f63bf94cdf490151886354e08d3e12d
- Reports/usb-loop-1218/run-resources.json  6ac485ba00181770917640d965aaa8bce62fde3d514a471a415805019cd4725f
- Reports/usb-loop-1218/scene-check.json  6f975e55bcd7d5c372c8cccad420885968c1fe0368326a6a29d8cc5b8e1c8ade
- Reports/usb-loop-1218/remote-check.json  6f975e55bcd7d5c372c8cccad420885968c1fe0368326a6a29d8cc5b8e1c8ade
