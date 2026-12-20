# 植物启动阶段手势采样

父提交 c2adda85b0fab825d4501c0817ed7fea4d702640。r1 给原有编辑器检查加计时，r2/r3 在等待回包和首次主视图截图之前继续处理到期的静止手样本。首图在 GPU 额外暂存一张 1024 方图，约 4 MiB，结束后统一读回释放。仅编辑器测试变更。三轮分别收到 173 条 CPU 实时 YOLO 回包，固定公开校准图，模拟手和头姿。两盆 ID 区分、两套 A/B/C/D、断流重获后 B 均通过。核对 1864 输入和 1840 项还原，最低可用内存采样 3.766 GiB。

| 轮次 | 截图就绪后等回包 ms | 首次主视图捕获 ms | 启动阶段最长采样间隔 ms | 全程最长 ms |
|---|---:|---:|---:|---:|
| 对照 r1 | 0 | 72.5 | 127.3 | 127.3 |
| 新版 r2 | 27.7 | 53.0 | 66.0 | 105.8 |
| 新版 r3 | 13.9 | 57.0 | 84.3 | 103.9 |

启动阶段取选中后至首次 A 完成的手样本。等待从就绪后首次发现仍有未答请求算起，非模型推理时间。首图耗时不含延后读取。对照未额外等回包也有长间隔，长间隔与抓图同段，无法单独量化各因素。两次复测全程最长均在第 63 条回包附近，另有一次在 155 附近超过 100 ms。无动态实拍、真手或 PICO 性能结论。

![左至右为对照和两轮复测](views.png)

![从上至下为对照和两轮复测](compare.png)

已看两组拼图。每次对照主图及 96 张裁切帧，透明度大于 50 的区域交并比主图均超过 0.999，裁切帧最低 0.901。compare.py r1 r2 r3 依赖本地证据。control.cs.txt 仅为对照快照。

## SHA256

- Assets/Editor/CalibratedRoomMagicChainChecks.cs  e496fa130ca03bd940bf349368fa2e17bd329cab7bb95e984c53c52a642f3e34
- Reports/plant-cadence-20261221/run.ps1  aa50470c5a47ab65b5cc168a62b37d76d5696bdf7313f9636a104db165c8b15e
- Reports/plant-cadence-20261221/verify.py  6c6f07326899fd81d5c5090981731eb489546e8536bfb20401c9bd715d9428c4
- Reports/plant-cadence-20261221/live.py  de4fa28926d64dc5e51014271bbcc5d1a656f436f0a51799be399fc94195ec3a
- Reports/plant-cadence-20261221/control.cs.txt  917c5bd33de980f7c55146a3aebb76bfe5ccc56b71163dac9f0617fe5315615a
- Reports/plant-cadence-20261221/compare.py  25a88a2190414d3cb9b3a541ed05fa830caa4becd1bb405b59b1b81e7198ee63
- Reports/plant-cadence-20261221/compare.png  8b19d5f7dd6210b41e50086bbbbbcf4d3726a4892bdd368f94927ef8307c8c43
- Reports/plant-cadence-20261221/views.png  f71ce07d0b5a53c3accd2be26933126c940279746e08700e76030edb49a667cc
- Reports/plant-cadence-20261221/r1-trace.txt  81dd0bda5b5de5a09999318115736ccf89aa58fb0bc2ed552719525614a16fa7
- Reports/plant-cadence-20261221/r2-trace.txt  f04dc1a66d23c3dfb99a3c54331425048384911c9683edb10e3539051f7f1e9f
- Reports/plant-cadence-20261221/r3-trace.txt  305e771a53d57477cd584cdcc197bbd40af806e9b0636743dc17e7e0cbf516b5
- Reports/plant-cadence-20261221/r1-checks.json  5512dc247179b92957cdd761b9b1905b49723e20493a4f16607c6af4bf9103fc
- Reports/plant-cadence-20261221/r2-checks.json  fd8ddc8cff6ee8f54ae6277e615315157cab4f81ce8d3f7dd05aab858abc9b71
- Reports/plant-cadence-20261221/r3-checks.json  84d69d9d93d1bc3d440acb09586f1060cccc90f81e175d0a78c2bb50644b38f0
- Reports/plant-cadence-20261221/timing.json  abbc331271cd8aa0510cf02fcb933bef29f89b78b1df0d143c25a0c59eadc8b9
