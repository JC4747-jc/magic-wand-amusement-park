# 漫画宠物 · 重新定位后的梦泡

2026-12-21 21:11 +08，来源 b05c9075a1d70bfb24855a240eb230683ae205fd。ParkActor.SetTracked 保留失去定位立即隐藏和拒绝交互的行为。重新确认同一目标时，已展开的梦泡从 42.525% 平滑回到原尺寸，约 165 ms。尚未展开到这个大小的梦泡从中断进度继续，已关闭的梦泡保持隐藏。未修改校准位置、跟踪时限、手势和权重。

保存的 BridgeStereoFusion 进入 Pet。Unity 编辑器、CPU YOLO、Total-Recon 每物种三张标定图循环、桌面合成姿态及手势。沿用 [pet-wire](../pet-wire-20261221/README.md) 的 DEV_ONLY occlusion 736，运行 live.py cat 3 occ736 和 dog 3 occ736。编辑器检查使用 metric.cs.txt 加回放横挥步幅补丁。猫 46、犬 47 次回复均为单 ID。分别完成四种手势，暂停发帧 0.9 秒后恢复，前三个新鲜观测中的第三次恢复。已展开梦泡尺寸从 0.08505 单调回到 0.2，保留好感度和图案，中断前的握拳松开无奖励，新动作只发一次，重置通过。主相机恢复截图已查看，猫鱼和犬骨可辨，整体偏小。未覆盖真机、持续空检、切换 ID 及中途关闭时的画面。

另用 probe.py occlusion 仅在隔离服务把阈值降到 0.01 诊断 dog031。六帧按同类 IoU ≥ 0.5 匹配的最高分依次为 .111、.616、.276、无匹配、.147、.032。保留生产阈值 .399。verify.py 从本地日志和夹具生成 checks.json。未将低分框用于恢复。

![猫](cat-occ736.png)
![犬](dog-occ736.png)

## SHA256

- ParkActor.cs 9aa6ee90568177be0b1692ae00339d642a090ba40acbca17c0f2d5830b85d710
- live.py 4fbd1f404768f9afdcb225be6c4726118d84e8b9890e49e8be41504823e8229c
- tap.py 2adcf0a7edc1ca169a7a4eaa49f3a405984ccccf04d04cb74d2bcc650296f4f2
- metric.cs.txt 447afa3d396c25d0690b46da63400b72279a3e7f4f94583603f04ea48ec3e5cd
- run.ps1 9785097c6c1ef6dbd309b39b4a11d8810b45c2616b82959d588d16fc2ee0743c
- probe.py fa84c3012b11d9be5069eb277a45b19f8ae5eb8250670b391139c8f204781cbb
- verify.py 1f8e77d4fd5248661a53cd094b9fde482942196f9fb1d1dff7c2d93cdb3601ca
- checks.json f801cc2cca2d947f7f234bb65892f1bd4c0e9dece72385c84716760d6608b6d5
- cat-occ736.txt e5950fa86e145bccdfa826a97ea20ed9d89ebc1e4010dc7260bf165a7589ff68
- dog-occ736.txt 77b2b1e827ebaad447a1d05e170bcbd2095baad25a455fa17035d3f22842e45d
- cat-occ736.png a3c754fce9ca2994b372356b9ccc263672e771c5e46856dcc2c46a2b7d17e08b
- dog-occ736.png c4266fba1099dfc87fc2ab57fcc9d33c53d8922706327d3724beb2e49f41ca97
