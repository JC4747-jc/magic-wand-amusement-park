# 出租屋双目匹配与本机 YOLO 联动

2026-12-22 00:40 +08，来源 54aaad80e979421fd25630ae1ea3eb50afa8eb15，r1。BridgeStereoFusion → Confirm room → ParkRoom。原 JPEG 发送器和 TCP 接收器连接 127.0.0.1 的 CPU YOLO。重复 Playroom 公开照片，搭配标定双目数据、给定头位姿和模拟手势。9 项路由单测通过。yolov8n.pt SHA256 为 f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36。

## 结果与限制

全帧定位检查未通过。328 帧识别出同一把椅子，第 1 帧 308.5 ms，超过场景 300 ms 时限。ParkStereoReceiver 拒绝过期定位，保留识别。第 2 至 328 帧的编号、时间戳和耗时逐项匹配，均仅做平移定位。327 帧接收延迟中位数 118.3 ms，P95 160.1 ms。断开时服务记录 10054，Unity 无读取错误。四效共存、失追清空、三次确认后恢复及重新放置墙面均通过。

已看 room-main、recognized-room-effects、swan-lake-palm。调试菜单仍占左侧，右侧可见极光雪山湖、水母、糖果雨和地面光效，掌心粒子偏粗。历史文件名保留，画面无天鹅。未验证真人手势、头显透视合成、真实定位精度或模型泛化。

## 复查

默认 verify.py 保留全帧断言。verify.py --audit-recovery 单独检查首帧过期及其余全部恢复，checks.json 的 allFramesLocated 为 false。依赖本机同名 r1 子目录和 Reports/bridge-room-chain-20261122 下的运行日志、隔离工程 .codex-tmp 截帧与服务单测日志。1860 项 Android 输入及 6 项编辑器输入与 Git 对照，隔离工程已恢复 1840 项。checks.json SHA256 为 cfc0861ebb062f68f0ccc83abd1345c77513d8f16d1ba5d3cfa093963e0c976e。

早期预检因可用内存不足退出，先加载服务只余 5.67 GiB。改为 Unity 通过文件预检后加载服务，保留资源监测，最低采样 3.573 GiB。后续需在独立冷启动和 PICO 上量测首帧，继续检查植物联动。
