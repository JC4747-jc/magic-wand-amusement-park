# 宠物相机输入与默认模型复测

2026-12-22T04:38:01.039015+08:00 · mr/jc 41636287e079689fa2c01d65ea5febabe7d957a8。应用输入对照 android-bud-20261222/candidate-input.json。服务从 c8021bf0 提取，按基线 Git 对象核验 15 个服务文件。应用、模型、阈值均未修改。

## 生产链路

- Assets/Editor/ParkContentBuilder.cs 第 75–76 行将接收器绑定到 PicoYoloFrameSender。BridgeStereoFusion.unity 中该 GUID 仅出现一次，第 1726–1729 行配置质量 90、长边 640、每秒最多 10 帧、编码前纵翻。第 1791 行的质量 70 属于另一个组件。BridgeStereoBuild.cs 第 73–79 行也设置了前者。
- PicoStereoCapture.cs 请求双眼 640×480，去掉行尾填充并生成灰度。ParkStereoReceiver.cs 第 121 行装载原始 RGBA。PicoYoloFrameSender.cs 第 229–261 行在此尺寸无需缩放，纵翻抵消 Unity JPEG 行序。接收器第 198–203 行在该配置直接使用检测框纵坐标，宠物使用普通匹配。双向仅作对照。
- tcp_server.py 第 420 行用 OpenCV 解码。Start-ParkBridge.ps1 没有覆盖 detector_config.py 的默认推理尺寸 640。scene_profiles.json 的 pet 默认用 yolov8n.pt。前次补边、缩放和 736 推理是研究变量，未发现主入口主动做这些变换。传感器实际视野和行序仍需真机观测。

## 完整入镜的 32 帧

每格按帧去重，依次为置信度至少 0.5 且 IoU 至少 0.5、通过普通匹配、通过双向匹配。后两项分别计算。

|模型|正确|错类|普通匹配后仍错认成犬的猫帧|
|---|---|---|---|
|default|9 / 5 / 4|10 / 4 / 1|cat053_12, cat024_8, cat024_12, cat024_20|
|occlusion|18 / 8 / 3|3 / 1 / 0|cat024_8|
|candidate|14 / 6 / 5|3 / 1 / 1|cat040_24|

默认配置错类并非全部源于截断。候选在完整帧上错类较少，但若连同 28 帧截断目标一起计入，candidate 有 6 个错框通过普通匹配，均来自 cat040。三个模型均不据此晋级。下一步使用真机同帧左右图、实际发送 JPEG 和回包核对方向、标定及最终选择。

## 验证范围

公开研究录像的 960×540 已保存双目帧各取中央 640×480，不重采样。该取景仅用于适配录像，不能推断头显视野。左图 OpenCV JPEG 90 模拟发送，并非 Unity 编码器逐字节复现。双目灰度按原始通道整数公式生成。三轮各 10 段连续 21 帧，CPU 串行 PICF v2，默认轮原配置，其余 DEV_ONLY。630 次回复，仅 60 对有标注。未模拟实时帧率。使用实际 C# 匹配器、模拟焦距基线和样本门槛，未验证实际距离、最终目标选择、手势或 PICO。

本地依次运行 compare.py 参数 default、occlusion、candidate 各配 640 center，再运行 check.py。依赖既有本地录像、权重、Tools/check_pet_stereo_pixels.py 和历史证据。[结果](results.json) 含全部 60 对的框、被裁帧清单、应用与服务输入、权重及本地日志摘要。原始数据留在本地。
