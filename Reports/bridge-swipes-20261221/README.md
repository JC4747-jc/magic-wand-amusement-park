# 六场景横挥 C 回放

来源 d6cc2b39612b29fc04d7471b259266c15694bd79，2026-12-21。只改隔离编辑器测试。与 android-palm-20261221 相同的 1858 项源输入加两项测试文件。原 BridgeStereoFusion 菜单依次进入六个已保存场景，使用 Virtual test 和模拟右手，每次返回检查旧实例释放。无实拍、实时 YOLO、头显或手部硬件结论。

v4 在目标中心附近保持张掌 0.53 秒，0.18 秒横移 18 cm，保持静止至观察结束，再反向施法。每个方向恰好识别且接受一次，12 次均观察到效果。树由夏入秋，昆虫旋转，石像卷轴显示，出租屋水母与湖面同显，植物长大再缩回，宠物梦境破裂并出现粒子。出租屋湖景和宠物开泡直接调用 B 动作作准备。单次轨迹最大采样间隔 17.67 ms。swipes.tsv 正例列为场景、方向、cast、次数、样本数、最大间隔秒。负例末两列为识别数和接受数。UI 占用、单帧手丢失、间隔过长、超距、竖移、静止共 72 条均为零，负例使用同帧合成时间序列。详见 effects.txt。

v1 送完样本后中断导致换季取消，v2 植物回缩到 0.067 时观察过早，v3 第二次梦境准备期间手丢失。v4 逐帧持续送手、植物观察 4.1 秒、重新开泡期间保持掌位。失败记录见 diagnostics.json。已看 6 张 768×432 主相机收尾画面，湖景与水母可见，卷轴小字难读，昆虫与宠物收尾图不展示瞬态。最低可用内存采样 4.34 GiB。核对隔离工程 1840 项恢复。

HCI eae26868f857a7607a9fa2973fe9bc88c0260740 的 README 第154行写 1.5 m/s。BridgeTest 启用的 SwipeGestureDetector、StudySpec 对应 0.85 m/s，XZ 比例 0.65，局部和全局冷却各 0.5 秒。当前 Park 仍按张掌、轴向占比 0.9、平均速度 0.55 m/s、冷却 0.35 秒等条件判断。本次水平 1 m/s 和大间隔正例不能证明两套阈值等效。下一步核验边界与实际动作仲裁。

## SHA256

- Reports/bridge-swipes-20261221/verify.py  fa3a4b7dd82bcb48a9a8b6c442145cc6c9831a1010812a09e8716ad60726a59c
- Reports/bridge-swipes-20261221/run.ps1  97843944f4d34335b8aed50ca81e5dbb0b94e1d02620de42137872813268481b
- Reports/bridge-swipes-20261221/routes.cs.txt  6983606b4a03e1d7ae2aacd3f7276159898bc37d53035a3b78d8de040b3e67e6
- Reports/bridge-swipes-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/bridge-swipes-20261221/evidence.json  7907dfd5cd715deb376a4fbfe8bbe684b0c2e23881f8958f32abf1123dfeb003
- Reports/bridge-swipes-20261221/diagnostics.json  9d6224e6bb4e5426f51f50beaa186fe9b16c91b4800bc531b560b79316e38d8c
- Reports/bridge-swipes-20261221/swipes.tsv  1215cc7486bc4896364211bd896db9264726d91db21320837057027a4682f642
- Reports/bridge-swipes-20261221/effects.txt  eb3110f518baba1c38efea88251d950136c1c5dfb8f7e0f8226e45b9fd67cc3f
- Reports/bridge-swipes-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/bridge-swipes-20261221/routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/bridge-swipes-20261221/ParkTree.png  7789cb5e8f22daed75b749229aaa524242c5dfd059453f63f63dbcd2dbfb16df
- Reports/bridge-swipes-20261221/ParkStatue.png  2e16d4304eefcc8bedf394cfe251d273b82e50a654a85d22cc5a975a5ac12e84
- Reports/bridge-swipes-20261221/ParkRoom.png  0d799c51ae74b6ce7534a6f4fc7a238377ee46ce31f810e2df56db8b9bcbc508
- Reports/bridge-swipes-20261221/ParkPlant.png  e4c48882f8593337ec0f8dae90711209cc8a483d2d20a8296d8657ed6d90af72
- Reports/bridge-swipes-20261221/ParkPet.png  e696d592367f9e2e58e1e0350685ec9e01f4517000d338b608e1baf58b5528d6
- Reports/bridge-swipes-20261221/ParkBugs.png  b38959f8e20f9dee90641be2ce75074ac430b85ed7b5ae89cb35e755a3e0777f
