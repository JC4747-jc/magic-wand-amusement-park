# 出租屋墙面定位与失跟恢复

2026-12-21，父提交 33192685dc45b036a94e8f501fe918169ceea94e。只更新 Editor 测试与回放证据。BridgeStereoFusion 确认出租屋后进入 ParkRoom，原发送与接收链路连接本机 CPU YOLO。固定椅子图反复传输，双目与位姿使用测试夹具，手势为模拟输入。324 个连续回包均为同一把椅子，不能当作 324 张独立图，也不能代表 PICO 实拍准确率。未训练或更新模型。

测试按采样时间模拟 1 m/s 横挥至 17.4 cm。用菜单进入墙面标记，检查按住、阈值抖动、失跟、UI 抢占、过窄和高度差，再捏合确认。将网格顶点投影至标记坐标系，左右各 20 cm，底边误差在 1 mm 内，静态网格离模拟墙最近 3.5 mm。检测目标移位 6 cm 时窗位置和旋转保持不变。动态着色器顶点及头显透视遮挡未测。

原核验脚本仅预期 5 次动作，已按现有重施、撤销及手部中断过程核对完整 17 次事件、8 个重施检查点与 4 组横挥。聚拢和释放时分别中断追踪，清空临时效果、保留定位，新 B/C/D 恢复。暂停回包至目标超时清除定位，重新识别后三次确认并重新选择，B 仍需重新标墙。已看 r1.png 六帧及 r1-recognized-room-effects.png，近景湖面裁边，黑色区域为编辑器透明背景。未验证真手、动态场景、其他共用测试分支或 Android。

本机依次执行 live.py room r1 与 verify.py room r1，复用隔离工程和原夹具。验证 1858 项工程输入与 6 项测试输入，主工程 1840 项恢复。最低可用内存采样 3.532 GiB。r1-checks.json 保留源文件、服务、回包、日志和图像哈希，r1-trace.txt 为事件记录。

## SHA256

- Assets/Editor/CalibratedRoomMagicChainChecks.cs  fc4b2899762a8c2ad1003ea6a14ee2a1bb600ebe2a96c1a4ab2ffa403376debb
- Reports/room-anchor-20261221/live.py  ceb44436455f1570e07833957378c27e2f919fa6f2507500ef996bac81265bb0
- Reports/room-anchor-20261221/verify.py  09a18abeb3437f9cdb6e088aa50450a58462504cae445f0cb0b63c334dcd5b08
- Reports/room-anchor-20261221/run.ps1  5625e34c84b98dcf7ba2925ba7c8f90f3104ecc51a4b9a0837499d1da3ca57cd
- Reports/room-anchor-20261221/r1-checks.json  62afcb31dc7709ce463857133d4acf77f40372342bab7aa67112cd846ddcb581
- Reports/room-anchor-20261221/r1-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-anchor-20261221/r1-trace.txt  53e10f3a0d410dd8fa4e7e77e22f3bb932d715eaa60f46268661cebd9b0bd439
- Reports/room-anchor-20261221/r1.png  d324b77287599e5b17748c51ed99ff5e0905e67a06779ce86bd9ced020a806ab
- Reports/room-anchor-20261221/r1-room-main.png  189488308042124fe0fa964809ce7ff979543e7b77dc6e68e7d81dfa12018bc0
- Reports/room-anchor-20261221/r1-recognized-room-effects.png  b4b59be80e7eaab93ea583ea5df6f32a2804192ec03c50f1221a1062fc3155f9
- Reports/room-anchor-20261221/r1-swan-lake-wall.png  33ff7809cb09a511e3fed580b39b1aa19edc201da806572e5a8c4c4264101e41
