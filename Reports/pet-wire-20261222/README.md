# 宠物识别 · 核对 PICO 与电脑同帧记录

2026-12-22T04:42:10.412573+08:00 · mr/jc 22b66e8c0714290228f426b55053ca6a4f789397。适配 831e1831 录制格式，无需更换 APK。仅在排查实物识别时使用，虚拟动画测试无需运行。

## 录制

先征得现场人员同意，镜头避开个人信息。仅在获准使用的设备上操作。在头显应用 persistentDataPath 放置 record-stereo.enabled 与 record-hands.enabled 两个空文件后重启应用。沿用已有的 5005 端口转发和 Python 环境，关闭同端口服务后在仓库根目录运行以下命令，最后一个目录参数需为本地私有新目录。

```powershell
python -B Reports/pet-wire-20261222/wire.py --record-pet D:/Private/PetRun01 --host 127.0.0.1 --device cpu --headless --prewarm-scene pet
```

选 Pet 实物模式，直接对准单只猫或狗，做一次手势后退出。头显最多记录 60 对，每秒最多一对，手势日志从启动起限 120 秒。PC 只保存 pet 包，首包起限 120 秒、1200 帧、128 MiB JPEG，余量不足 2 GiB 时停止记录。录制写盘可能增加延时。其他服务功能仍由原 tcp_server.main 处理。结束后移除两个开关，停止服务，把头显对应的 stereo-replay 目录复制到本机私有位置，勿提交影像与手势日志。

## 核对

使用安装 numpy 和 Pillow 的环境。下面第一个目录换为实际头显录制目录。

```powershell
python -B Reports/pet-wire-20261222/join.py D:/Private/stereo-replay-01 D:/Private/PetRun01
```

严格校验双目、姿态和回包，缺失回包会报错。按帧号、发送时间、场景和尺寸匹配 PC 原始 JPEG 并验摘要。rgb_mae 与 flipped_mae 分别为原方向、上下翻转后的颜色平均绝对误差。接近时方向不确定，需查看原图。摘要只验证文件一致性。

hand_context 仅列被接受的宠物施法。target 来自施法后选择，linked 表示最近一次已录回包能按帧号和采集时间找到。classes_in_referenced_reply 列出其中同一 ID 的类别。中间可能存在未录帧，不能据此认定某帧导致了选中。无手势记录时列表为空。缺少日志、没有施法和真机通过需分别判断。

## 验证

[本地检查](checks.json) 覆盖 6 项新测试和 27 项既有检查。probe.py 为本机有界回放脚本，使用研究录像、默认模型和真实服务，10 次连接 210 帧，所有 JPEG 与 PICF 输入字节一致，回包头逐帧匹配。与上轮默认模型相比仅归一化随机会话 ID 前缀，210 帧检测列表一致。双目与手势关联使用合成测试，待实机采集。未改 APK、生产入口或模型。
