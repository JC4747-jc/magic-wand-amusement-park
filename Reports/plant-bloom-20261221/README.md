# 植物开花时保持对白可读

父提交 7eee5133d941d01924f5751ff79928767214a7e0。ParkActor 先更新开花姿态再更新对白。对白以叶冠深度为基准，加入花梗和六朵花当前包围盒的最高投影。沿屏幕向上让出间距，靠近上沿时按剩余高度限制字号缩放。未改变花盆、花期或手势。

![35 度开合局部](bloom.gif)

[原版正面](r1-grownOpen_0_0.png) · [新版正面](r2-grownOpen_0_0.png) · [新版俯视](r4-grownOpen_35_0.png) · [采样证据](evidence.json)

Unity 编辑器加载 ParkPlant，虚拟目标、35 cm 拟合、模拟维度与额外 Bloom 操作。960×720 主相机，距取景中心 1.15 m。检查脚本对烘焙叶片和花梗、花瓣网格顶点求最高投影，与面板底边比较。负值表示垂直范围重叠。每轮 6 个状态各测 0、35、65 度俯角和 0、±60 度方位的全部组合，另取 50 个开合时刻。花盆矩阵全程按采样核对，清除、撤销、中断重置、失追门控均通过。

|轮次|盛开高度重叠|开合高度重叠|104 组最小间隔|面板离屏幕边缘最小值|
|---|---|---|---|---|
|r1 原版|15/18|25/50|−109.04 px|79.66 px|
|r2 新版|0/18|0/50|6.58 px|13.45 px|
|r4 新版|0/18|0/50|6.91 px|12.34 px|

固定角度与 r1/r2 正面动态取样在改动视角后直接调用对白定位。r3 尝试固定相机做持续播放，机位漂移，未纳入统计。r4 改用 XR Origin 摆位，动态段逐次检查 35 度机位，不手动调用对白定位，动态间隔最小 8.32 px。动图来自 r4 主相机局部，按采样时间近似回放，开合段之间包含固定角度检查停顿。已查看旧版正面及新版俯视中间、盛开原帧。未验证其他距离、出屏场景、真手、现场 YOLO、Android 或 PICO。

run.ps1 -Checkout 指向校验工作树，-Run -Tag 指定批次。r1 使用父版本两个 ParkActor 文件，脚本复现时从同哈希的 ParkActor.cs.txt 与 ParkActor.NaturalPlants.cs.txt 读取，可从父提交原始字节恢复。r2 和 r4 使用新版。verify.py 复核本机产物，按旧 Android 清单与父提交卡牌增量核对 1858 项输入，另计上述改动和临时编辑器检查。隔离工程 1840 项已还原，三轮通过运行的可用内存采样最低 4.16 GiB。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  0b55bc6c6b44420607d047f1ab442bdf9d237986c245003a6ac2328e383ee1e9
- Assets/Scripts/MagicMR/ParkActor.NaturalPlants.cs  74bf27868b59ffff315846159c564fd5cd3bce5df9879e35481bd27eac2c6223
- Reports/plant-bloom-20261221/run.ps1  4c355b91f3a027df5152a78f313310e89fb8d0b26af68d99a791fa5d0ec20737
- Reports/plant-bloom-20261221/verify.py  e396c8f14f2fd84cb23449ad11d2d3553dd301bf2a5ba45e34433fa8390bc0c1
- Reports/plant-bloom-20261221/Replay.cs.txt  85b0de8a2440dbed55df4a450d2bab1f8b7f7c93dee3a85286f2595f5dd28c45
- Reports/plant-bloom-20261221/Live.cs.txt  0f40fb39791ea332ffc7fde3f1fa0e69c65f061e8679d11a8a35cec3968989fe
- Reports/plant-bloom-20261221/Rig.cs.txt  0fb3b5b15236ec42fc21ecac70614e78a5eae0fb87bb8f4b3fc5486293977aca
- Reports/plant-bloom-20261221/r3-failure.txt  10cb1a0fdbe30fc5884fa6031d8c784f80959924e75765692250f9e38fa5c50d
- Reports/plant-bloom-20261221/bloom.gif  cfc8f355f6d74c9b77e1c1b8af23878c6eb54dc189a83f7ae30a4e9fb7c4258c
- Reports/plant-bloom-20261221/evidence.json  5d4833cd48d100fcdfd0b9bb5a35c56eb3bc8c24411974babe7476e6a398b23d
- Reports/plant-bloom-20261221/r1-result.txt  4306c0d0e62ac729086ac0f9a8316b97c840e1314807ab12d42487dab13bddf2
- Reports/plant-bloom-20261221/r1-geometry-samples.txt  89d4e009fd64261f908e44cb649bfb325de1e8f8017af4ae81d89a6484a51071
- Reports/plant-bloom-20261221/r1-angles.tsv  bdf326eafb07a08b5f517e076ca28dddc76d9010e06ef49852d2ddf2f201bd69
- Reports/plant-bloom-20261221/r1-motion.tsv  d4057356fe93db9c12310a3909df0b4cae943b1c85729a70fd3e35903c6d79c1
- Reports/plant-bloom-20261221/r1-grownOpen_0_0.png  5c9b3afeac688e9b61b0b243bef0c0ec16c53826994824c4a3efe40cf211cda4
- Reports/plant-bloom-20261221/r1-grownOpen_35_0.png  782d842a587819f849346e82476f3336c8f72d59a4018b5d05231620b5b4d40c
- Reports/plant-bloom-20261221/r1-smallOpen_65_-60.png  580143744dc9eb254db92b8b4e09b9a69627882caba939d6358bff3239b156ab
- Reports/plant-bloom-20261221/r2-result.txt  aa59373ba0ca3844b1af9fd8e62af080dd85ddceba8e74485b67d9a6a9f2b90f
- Reports/plant-bloom-20261221/r2-geometry-samples.txt  251bc812d127e0d11a23200ed0375f6f2571dfba8770195db0cfd77ee5f8331b
- Reports/plant-bloom-20261221/r2-angles.tsv  3e0bbccc864e89d39ab5beb8211c7df89d2678d85e6827fa6e34d1ff9f651ecd
- Reports/plant-bloom-20261221/r2-motion.tsv  65f01376d5757d87e7101c10e179a16a4491e793bea754c014c01fd49c0a0659
- Reports/plant-bloom-20261221/r2-grownOpen_0_0.png  e0e0bffd914b26e6e2e8b6f25031898ba027c893d605dd1e9b2c016ad3a4dbc1
- Reports/plant-bloom-20261221/r2-grownOpen_35_0.png  176aae31060d6a16ca55e6c943387c0e1c08b785bb3414bab1b0243390b6f4db
- Reports/plant-bloom-20261221/r2-smallOpen_65_-60.png  cff8e527f46b4e5fbfe447b15910d20d72d89077068845b0484d85e9d919c3fa
- Reports/plant-bloom-20261221/r4-result.txt  1ea78237285c427b2cabb28e29cb0340179bacc77bc9384778aeca99cdf36517
- Reports/plant-bloom-20261221/r4-geometry-samples.txt  6fd344f6d310ac14ee2ed056e3fb40e04bad4fc3fda9dc7177f16ec9419850c1
- Reports/plant-bloom-20261221/r4-angles.tsv  9bef7b839f0569f3692b2be28b632aed719c336ff5e493644efa425fa65267f0
- Reports/plant-bloom-20261221/r4-motion.tsv  555696413cc66b72e5f392328c108e5f1082890ac9f0791af92e87bdb2fecbcd
- Reports/plant-bloom-20261221/r4-grownOpen_0_0.png  f8cb7efd4dd382a6f3b961b0094c75b13c756c669ccf347c5db8172ec019a45a
- Reports/plant-bloom-20261221/r4-grownOpen_35_0.png  b53793b72ce4781b062080b291fec00dcafcedd41cf6d07fe20cc22c420347cb
- Reports/plant-bloom-20261221/r4-smallOpen_65_-60.png  53f0932b6391e445604d2a754b690caa0d699ffb13eefb4a52274612df8fe170
