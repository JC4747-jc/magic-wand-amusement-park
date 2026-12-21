# 六场景实物识别核对

默认配置只可尝试 room（椅、沙发、床、餐桌，不含灯）、plant（盆栽）与 pet（猫狗）。三者使用通用模型，PICO 待验。tree、bugs、statue 未配置权重，工具会在启动服务和创建录制目录前退出。可用完整的 --profiles 参数指定独立配置。启动输出 configured 为配置与 Unity 的交集，unavailable 为缺项。权重摘要用于追溯，不能证明精度。

适配测试包 7773b5fa。虚拟动画测试无需运行。每次选 tree、bugs、statue、room、plant、pet 之一。仅在获同意的私有环境录制，避开个人信息，记录留在仓库外。

头显应用 persistentDataPath 放置 record-stereo.enabled 和 record-hands.enabled 空文件后重启。沿用现有 Python 环境与 5005 端口转发，先关闭同端口旧服务。以下示例在仓库根目录运行，录制目录必须是新目录。

```powershell
python -B Reports/park-wire-7773b5fa/wire.py --record-scene room D:/Private/RoomRun01 --host 127.0.0.1 --device cpu --headless --prewarm-scene room
```

进入 BridgeStereoFusion → Confirm room → Room，选择真实家具，按提示施法，避开 Virtual test。其他场景请核对已启用模型并按需去掉预热选项。电脑端最多录制 120 秒、1200 帧、128 MiB，剩余空间不足 2 GiB 时停止记录。结束后移除两个开关并重启，将头显本次记录单独导出后运行

```powershell
python -B Reports/park-wire-7773b5fa/join.py D:/Private/HeadsetRun01 D:/Private/RoomRun01 room
```

核对帧号、时间戳、JPEG 摘要和识别回复。两种方向的像素误差供人工比较。matched_action_counts 只统计能对应选择和最近回复的动作，无法证明选中正确、施法成功或画面达标。10 项本地测试使用生产 PICF 解析函数和模拟服务，未运行真实模型或头显。当前输入与版本见 preflight.json 和 preflight-tests.txt。evidence.json 与 tests.txt 对应上一版 bccbb86f。
