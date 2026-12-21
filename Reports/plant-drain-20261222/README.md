# 植物实时测试末帧确认

来源 cd15ea47a2256df95cc25c20953b201907bcf817。仅修改 Assets/Editor/CalibratedRoomMagicChainChecks.cs，SHA256 为 741635d14d2d227eb426292f2b243bac252b9d56ca7262b8030c98a0fbeafe21。Android 及运行时代码不变。

上次预热测试服务发出 173 帧，Unity 只确认 172 帧。原测试可以在发出图像后同一轮确认 B 对话并取消接收监听。现在确认对话后，若有在途请求就等它返回，否则发出最后一帧。沿用原始帧号、时间戳、模型、目标与超时检查，核对选中目标仍在跟踪后才退出。严格检查要求服务收发、Unity 记录与定位日志逐帧一致，未保留排除尾帧的选项。

| 本机测试 | 退出前在途 | 确认数 | 末帧接收耗时 |
|---|---|---:|---:|
| 预热 plant | 否 | 174 / 174 | 103.8 ms |
| 预热 plant，第 156 帧起额外等待 65 ms | 是 | 171 / 171 | 173.9 ms |

两个独立进程都正常断开，服务日志记录 client closed while reading。9 个路由单测、双盆编号、选中右盆、两套四手势、2048 点重聚及失追恢复通过。各核对 1866 个输入，隔离工程恢复 1840 个文件。可用内存采样最低 3.802 GiB。公开 Plants 重复帧，编辑器模拟头手，真实本机 CPU YOLO，未验证 PICO 或真人动作。正常组第一帧回包到观察日志 47.5 ms，后续中位 5.0 ms，内部开销待细分。

在项目根目录依次执行 live.py warm、verify.py warm、live.py delay、verify.py delay。复现需本机隔离工程、服务环境及未占用的同名输出路径。probe.py 和 delay.py 在内存中插入计时，只有 delay.py 引入测试延迟。frames.txt 列依次是 rx 标记、帧号、发送时间戳、至 PC 收齐、解码、路由推理、工作线程、至 PC 回发、采集至 Unity 收到、采集至观察日志，时间单位毫秒。

warm-checks.json SHA256 为 dad16bd13c58d9565e1e813422ddc7e3df5c583d0df76b53e0bef5365b373da0，delay-checks.json 为 a51673bf50cc6cfadaebf81005523d9db673e8c5f4cb72e1cd9b3ec5577f247f。
