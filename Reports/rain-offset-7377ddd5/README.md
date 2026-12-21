# 出租屋糖果雨复测

候选 9ce0011f2c6e672fc7ca70cdd69e5f5c74849296 的 [Actor.cs.txt](../rain-fit-7377ddd5/Actor.cs.txt)，SHA256 335145ca62eda6a7581d6564ef1c37252e27f5f3a60c0285af1265eb8e6fb8b3。线上应用源码与旧包 7377ddd5 尚未替换。以下两项各自核对 1860 项基线加候选差异、测试脚本及隔离工程 1840 个文件还原。

## 虚拟目标 · 2026-12-21T19:43:27.1560628Z

原 BridgeStereoFusion 场景的 Virtual test 模拟手势回归。六个水平面确认点以近点为起点沿世界 Z 正向偏移 0、8、16、24、32、45 厘米。对每个确认点调用同一 PoseCandy 在 0.8 至 3.15 秒采样 48 次。以未缩放宽度 3 厘米为阈值，每点统计 968 颗次，网格投影都在 768×432 主相机内。宽度比依次为 50%、57.8125%、75%、92.1875%、100%、100%。确认点与交互中心未漂移。恢复平面后点击 Stop 检查 32 个对象隐藏。已看[近点](offset-0.png)、[24 厘米](offset-24.png)、[45 厘米](offset-45.png)，两侧包装能辨认，远端下落路径与地面光圈有投影交叠。测试未覆盖侧移和转头。

本机 verify.py 1，evidence.json SHA256 032555b37c8b1ad44ccce678e8531d9fc566d89ec4772755abad2529bdfb44ae。commit 字段指向基线应用源码，candidate 指向实际覆盖文件。

## 双目与 CPU YOLO · 2026-12-21T19:41:35.7959772Z

[四效同屏](../rain-stereo-7377ddd5/recognized-room-effects.png) 中糖果位于水母两侧上方，左侧为极光雪山湖，底部保留光圈。固定 Playroom 实拍照片重复输入和预录双目夹具，使用原 JPEG 发送器、TCP、非虚拟目标与模拟头手。通过 UsesPreviewCastPoint 的非虚拟分支保持 spread=1，未直接测量实物尺寸。330 个回复均为同一椅子实例，仅平移定位，接收延迟中位数 62.7 ms、P95 65.5 ms、最大 173.1 ms。四效共存、失追清空与三次确认后恢复通过。服务结束时记录 10054，Unity 无读取错误。

r1 启动前内存不足，释放临时清单后 r2 通过，最低采样可用内存 3.39 GiB。复核使用 ../rain-stereo-7377ddd5/verify.py r2，checks.json SHA256 dd225f8d3d60ee099645caf53716faf101d6eed94ffe3d1270f291573ec0982a。不代表动态视频准确率、实地定位、Android 或 PICO 验收。
