# 出租屋 · 连续施法与撤销

来源 a63bd30629b784070bfb12e96daba5664f8f4b99。原先 Undo 调用 Cancel 清空反馈池，恢复奖励标记后未恢复糖果。r2 在 A B C D 后再次 A B C，糖果数量依次 24、24、24，撤销第二次 C 后变为 0。失败断言与回放日志已保留。

ParkActor 将 D 的起始时间随状态入栈。撤销回到有糖果的状态时，检查跟踪和天花板，复用原池并按原起始时间恢复下落。r3 恢复后下一次更新时呈现。r4 在撤销回调内直接恢复位置、朝向和尺寸，避免输入晚于角色更新时闪断。

[主相机局部对照](recast.png) 已查看。第一行从左至右为重施 A、B、C 和撤销 C。第二行为继续撤销 B、A、D 和重施 D。第三行为撤销 C、B、A 的当帧和第一次 D 的参考帧。黑色代表透视区。r4 前六个阶段 24 个糖果对象起始时刻保持 13.5135536 秒，撤销 D 清空全部反馈，重施 D 起始时刻 26.2532043 秒。三个撤销当帧在视野内且宽度超过 1 cm 的糖果数为 22、22、24。湖景展开度与水母可见度在八个检查点均为 1。未断言 B 重播过程中湖景持续完全展开。

BridgeStereoFusion 固定椅子照片、本机 CPU YOLO、模拟头手、控制器 Dispatch 撤销。r3 和 r4 分别收到 168 和 167 次有效回包，重选、失跟清场和恢复后 A 通过。最低可用内存采样 3.309 GiB。依赖本地隔离工程和已有夹具，每次 live.py room 编号后对成功轮执行 verify.py room 编号，最后 audit.py 校验日志及来源。r2 使用来源提交的 ParkActor 和 r3 检查脚本，r3 对应两份 r3.txt，r4 对应本次提交。旧失败版只留作证据。未更新 APK，未验证真手、PICO 或所有施法排列。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  48f3545e837edd0d054684fa0fe424592602b7f720ed0014b0d4033f4725cffe
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  4e09f467b1ff96bdcf98c6b7d55700a382af3e5d66bd44034d6f570c1d0efc0a
- Reports/room-recast-20261221/audit.py  0c1cd2d641df6939b3ee4b3a5f82a574728a8a6f00914edc225a9fa0b4b9f341
- Reports/room-recast-20261221/audit.json  1bc9ae7bc5904932babcbc69405a1683909b625b69f33342bdabcfa5b7a6a094
- Reports/room-recast-20261221/recast.png  d9ab9413e7f8cebf75efe2bccaaf67596a62b72e0a2b4b8ee803280a75d8ac47
- Reports/room-recast-20261221/live.py  03e143763245e6374c0731415b82322a8513e8f2e18c1737099a156950c4c712
- Reports/room-recast-20261221/run.ps1  a024954cff0099800231d4273f0afd7a6ecdb79fc66c918e56a2652e77277f22
- Reports/room-recast-20261221/verify.py  13fed4fd19a19cfc379601ea873c9b913d85efb6fe808ef84004d39b2706fb2b
- Reports/room-recast-20261221/ParkActor-r3.txt  1b2aabcd1abdb6ed1883a86c5971012891b109b6aeac2ad5fa05f83f95e9a522
- Reports/room-recast-20261221/CalibratedRoomMagicChainChecks-r3.txt  e6517b1e30b9f755b57d1977f0227a355e196f2e13c99cd5d9751ea5d728efd5
- Reports/room-recast-20261221/r2-trace.txt  ebbaa12a181c1b8ea3238613cd3164aba6f97b2557fcf6efbdab0e20bdb47d0f
- Reports/room-recast-20261221/r2-result.txt  b1d7f89a872a37a8de2d16e67d5a63002d46ed052020f473a283472bbf98a036
- Reports/room-recast-20261221/r3-checks.json  2713db22f4460c5a1c8f7064e2ae220229aec423b62db51ee6d341bffbd85e69
- Reports/room-recast-20261221/r3-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-recast-20261221/r3-trace.txt  c794c2576e0881ff0dc5ba83e4724fde53def26c67b08fad325f9a4c54993a89
- Reports/room-recast-20261221/r3.png  91fd471914cac9d6eb860caddde8dd29ac931ad881b978f0f189a844bc46fae7
- Reports/room-recast-20261221/r4-checks.json  fc894fe9de2bcb49e2e2e11d51ab08103b2db3bad397e1a84811b15b562e6ff8
- Reports/room-recast-20261221/r4-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-recast-20261221/r4-trace.txt  556088ec8abf5d9c566211111fba0a18eb3554c1fe2e1a4391e9c895329f74ac
- Reports/room-recast-20261221/r4.png  6545511dcbbe2ff70b8531d1ee440cc8650daa9e5e50349e343327e01e7e9758
