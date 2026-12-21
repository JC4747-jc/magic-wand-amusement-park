# PC 场景预热和出租屋首帧

2026-12-21 20:33 +08，来源 0945cdb9ed2cc10b25fb373281e6a6f6dcaa758a，Android 834912cf66f7 无改动。在 object-detection-demo 的现有推理环境中使用 `python tcp_server.py --device cpu --host 127.0.0.1 --headless --prewarm-scene room` 可复现本机监听参数。预热选项也接受 plant、pet，留空沿用延迟加载。选定模型缺失时启动报错，未启用自动下载。预热使用空白图，跳过跟踪和发布，断开后等待工作线程退出并清空跟踪与发现状态。保留主模型和最多一个辅助模型。

| 本机公开图回放 | [上次冷启动](../room-tips-20261221/README.md) | 预热 room |
|---|---:|---:|
| 监听前额外预热 | 无 | 99.5 ms |
| 首帧回复 | 322.3 ms | 141.6 ms |
| 首帧定位 | 超过时限 | 192.5 ms |
| 可用定位 | 328 / 329 | 329 / 329 |
| 有效回复中位数 | 119.2 ms | 118.3 ms |
| 有效回复 P95 | 159.9 ms | 160.0 ms |

本次 300 ms 时限未修改。单次前后观察，不能推断稳定加速。Bridge 实际 CPU YOLO，公开图重复输入与模拟头手。第 3 帧后选中；四效、失追清除和同 ID 恢复通过。[编辑器共存帧](recognized-room-effects.png) 已看。另用测试替身验证两个连续 TCP 会话只加载一次模型但生成不同目标 ID，13 项单测通过。未验证 PICO、生产权重、GPU 或不同网络环境。

本机 D:/MagicMRSourceCandidate/room-warm-20261221 依 live.py 的 names 放置文件，三个候选取自工作区，其余取自上述源提交。根目录运行 live.py r1、verify.py r1，服务及输入哈希见 checks.json。对照 android-tips-20261221 的 1860 项生产输入，恢复 1840 项隔离工程文件，采样最低可用内存 4.23 GiB。

## SHA256

- object-detection-demo/tcp_server.py  890ab0c9e9c42d0c64c59e292109c0b574c283feaf2aa8de0c58fefb0e2c6b03
- object-detection-demo/scene_router.py  29d3065ff87b9a02c38449efb8c6e9fcf15330d7dc7f1d0a21465117fbcaf9c4
- object-detection-demo/test_scene_router.py  3e0a77fa2a31ca37abc6c5a620a1dd83d7bf9ab10e5642ea4fdf28d63faa1157
- object-detection-demo/test_tcp_reconnect.py  ddf525c5d0f112ba67802c6d4043873992006d27e0bb6b008d5053bd746110f7
- Reports/room-warm-20261221/checks.json  90ce17b3764bebb9a13ac5ef6374d92049819f17c84531d0b12307cb02977072
- Reports/room-warm-20261221/run.ps1  e47b015f0b31330de16a34f94658fac804ef82da15fbeeefcb80fb2540e375c2
- Reports/room-warm-20261221/live.py  1164f1c42f4c600940983fa12cb34f43651b640a4ea8fa45347f28590509cc82
- Reports/room-warm-20261221/verify.py  bef198808ec49cc81a9fa1c76a08efa6485ac8aa7aee545de8e37351cbeff2dc
- Reports/room-warm-20261221/result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-warm-20261221/trace.txt  7340b44c0f9041ef9129bf0af2dc8fd7cf122fc4ff45a6dd407c6582c0bcb654
- Reports/room-warm-20261221/recognized-room-effects.png  642a8da1fd5be32ae9cda864c967e1ff8874adac88905ad8cfe517b3974acbdf
- Reports/room-warm-20261221/session-tests.txt  ada1fcf388869541b8a60c45229b7498f23445ad8216a10b9bfbb5a73a694348
