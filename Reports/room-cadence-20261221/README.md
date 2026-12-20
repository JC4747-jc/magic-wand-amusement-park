# 透视出租屋 · 合拍期间手势采样

来源 84b8d4369502b1ded45b85bc97dcdb90374ea06a。上一轮 r4 回包 62 附近记录 116 ms 间隔。增加编辑器分段计时后，r2 同一阶段复现 104.950 ms。三视图采集前已距上一手样本 28.084 ms，采集及检查耗时 75.347 ms，其中湖面特写及其余状态检查共 43.049 ms。

只修改编辑器检查。等到手样本到期后同帧采集三图，将湖面特写 PNG 编码推迟到回放结束，主相机覆盖检查直接读 RGBA32 缓冲区。保留 30 ms 手步长及 100 ms 间隔日志阈值。r3、r4 合拍及检查分别用时 35.125、33.999 ms，跨采集手样本间隔 36.680、35.451 ms。末阶段最大间隔 45.364、43.874 ms，全程未记超 100 ms 间隔。三项改动一起验证，不能独立归因。

[三轮画面对照](views.png) 已查看。自上而下 r2 至 r4，自左至右为共存效果、主相机、墙面湖景。左侧菜单仍出现在主相机，透视区显示为黑色。沿用本机隔离工程，按顺序运行 live.py room 编号、verify.py room 编号，最后运行 timing.py。r2 使用带计时的对照脚本 control.cs.txt。每轮核对 1864 项输入及恢复后的 1840 个文件。BridgeStereoFusion、固定椅子图、本机 CPU YOLO、模拟头手，分别收到 73、74、73 次有效回包。四效果共存、失跟清理、重选与重新施法通过。最低可用内存采样 3.451 GiB。未验证 PICO 真手或设备帧率，未改变 Android 运行时代码。

## SHA256

- Assets/Editor/CalibratedRoomMagicChainChecks.cs  b3edf540d2f6e5befe4622f9df775acd81835e1ac5ce5342f342b38c2c81bbec
- Reports/room-cadence-20261221/timing.json  61e6f4d49c0f580c5279cad2b5df4be45320159c48684a67ce6715351715399a
- Reports/room-cadence-20261221/views.png  0355277fda31f3579b4ff02ac95a4e9b4651fbd9893e00e43329521eced0cda7
- Reports/room-cadence-20261221/timing.py  92bec95f7136cd592f481ea136901fb9a71abae48f17f8bd40fe6359185d284a
- Reports/room-cadence-20261221/live.py  b316ac7b26d752b4476e6dd09818677e2a5737453f69e5fcfe9b1697bdd630c1
- Reports/room-cadence-20261221/run.ps1  29492b8b055c1cc8f8ca269286f475effd202a773836207cb0d4d838ad9c71b4
- Reports/room-cadence-20261221/verify.py  13d31441b5d987f4343acdc3a681a09720e5db8b95c883f16d643899a6a4c4cc
- Reports/room-cadence-20261221/control.cs.txt  73631370721a3976210a5131593b1f580f08f247a24486dd88bfd6c6ebb87005
- Reports/room-cadence-20261221/r2-checks.json  ac58ef70fb5f722c2b5b56f5788804ac8321dc91c6f968bd693247616220f408
- Reports/room-cadence-20261221/r2-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-cadence-20261221/r2-trace.txt  02585fe8852ba95d192a5c1268bb3da3a74d06712609640624916c867198fceb
- Reports/room-cadence-20261221/r2.png  77b4002649cadf4f25c5a804d669a3967d7821e226bcbbf28b02d098db770b50
- Reports/room-cadence-20261221/r3-checks.json  2008c71209ed308528c40c6aa1ab863738bedca6b414b71a73f28e65e55bffe4
- Reports/room-cadence-20261221/r3-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-cadence-20261221/r3-trace.txt  3cbe27385474ae463835404190dd0567a775417c03283b349a3b6ccbdb883d44
- Reports/room-cadence-20261221/r3.png  3c5ae9bf0192f09d8b469afb099d928fbe698f8e5b954308ebe177563f29e9fc
- Reports/room-cadence-20261221/r4-checks.json  d8c2cb27cc4f753638eb8099a5d7182df20fbe149489c0b3afce121cc58a8235
- Reports/room-cadence-20261221/r4-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-cadence-20261221/r4-trace.txt  cb20d4594fbc0e60d72c0cdc7c0bafdf0323c719e2d397eef1947f2d6a268290
- Reports/room-cadence-20261221/r4.png  212378c668e031020df25ab0ae1fe79448aae6db122417ebf2811c0ce6268c5d
