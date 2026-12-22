# 发现模式 Unity 回放

**没有启动 YOLO 推理，未连接头显。** 使用真实 Unity 编辑器、BridgeStereoFusion → ParkPlant、原发送器与 TCP 接收器，测试脚本开启 discoveryMode，调用共享界面的 Choose 选择右盆，随后输入合成手势和固定头姿。原通用启动器、截图和日志的 live 标记在本轮仅指 TCP 连接。server.py 循环发送[已有 PC 检测](../discovery-lock-0507415a/frames.json)首轮第 7、8 条，把帧号和时间戳换成对应请求值。双目图像同步右移四像素。没有测试点击命中或实际摄像头。

生产源码来自 mr/jc 9b3826c323d6bcad4f5987b935c92b360af86480。[复核清单](checks.json) 以 0c2f5f59 的 Android 输入为比较基准，加上已核对的 ParkController、ParkStereoReceiver 和 DiscoverySelection 三项差异，另有六项编辑器输入。1840 项隔离工程文件恢复。此前 r1 实时推理启动前不足 6.25 GiB，p1 回放预检不足 6 GiB。内存恢复后 p2 通过，最低采样可用 4.219 GiB。

183 条交替回包，第 2 帧选右盆，第 4、6、8 帧定位确认。180 条对象记录仅有右盆。断流后第 161 至 166 帧确认次数为 0、1、1、2、2、3，第 166 帧恢复。初版核查误把恢复帧算作失跟，改按每帧确认次数核对。两套四动作及恢复后再次 B 通过。原始换行下运行 python audit.py 可复核。原机详细检查为 python verify.py p2。

[选中](main-plant-0.png)和[粒子散开](scatter.png)截图显示右盆与其上方粒子。选中截图的状态区仍显示等待模型和定位，候选按钮靠近植物模式按钮，需检查界面提示及实际点击。尚需动态发现推理、真实遮挡、Android 重打包和 PICO 验证。
