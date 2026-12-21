# 柳树 C 印记光带

2026-12-21 17:14 +08，基线 mr/jc 4a6e98a10e50c2c13f3c5d2ead9c6ef5067bd1f4。只改 ParkActor.NaturalTrees.cs。两个 LineRenderer 改成一张局部网格，两道弧各 26 对顶点，复用共享材质，随印记旋转、呼吸和隐藏。首次显示时创建，销毁树时释放。树干、贴合印记和触摸定位不动。

![同一时刻，上旧下新](comparison.png)

前三列为合成正交相机的三个固定时刻，最后一列是全树相机原尺寸局部。每次在同一帧关闭光带再拍，比较 800 × 800 图中任一通道差值超过 12 的像素。旧版三个时刻的外沿 4 像素带分别有 3948、480、2042 个差异像素，新版均为 0。中心 100 × 152 区域均未遮住。新光带差异掩码旋转 180 度后的重合率均超过 99%。全树机位亮相位的差异像素由 1934 降至 95，远距离可读性待头显评估。已查看对照图和 sequence.png。

## 运行范围

r1 集中抓帧出现定位过期 375 ms，改为收到新回复后分帧取样，未放宽超时。r2 原版，r3 细线、r4 平面对齐、r5 世界坐标均只明显显示一侧。r6 改用网格。verify.py 6 2 校验 1862 项输入，r2 使用 baseline.cs.txt，r6 使用 willow.cs.txt，适配各自渲染对象。对照采用相同机位、相位和开关方法。封印后无活动光带。隔离工程 1840 项还原，r6 采样最低可用内存 4.088 GiB。

BridgeStereoFusion 重复 Miti360 公开双目，研究权重实时 CPU YOLO，主链 151 条，失追帧 6、47。头手、偏移及多 ID 测试均有模拟。原始图片位于本机隔离工程 .codex-tmp/miti360-hci-willow-willow-mark-20261221-willow-r2 和 r6。生产权重、Android 更新和 PICO 真机未验。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs  acf3a65ac30d7e96b2154175f102a86208e99c36e97b51cacf1f023ddd5fd983
- Reports/willow-mark-20261221/live.py  f79791476943bc3056d36756482f75cd85f85ab633db424e413ec4e581c9d866
- Reports/willow-mark-20261221/run.ps1  a986ba3c7c2f824c6bf95f96e7e5edc6246600d0bf0c11d670ebd6d43c59a9f9
- Reports/willow-mark-20261221/TreeLive.cs.txt  d16ed4aa0fea33727267afefd1dafbccdc274981527ff991c79804137fd84272
- Reports/willow-mark-20261221/willow.cs.txt  81cd458d723f6e8a42ac2831f7d170afc4f40df2c1e9dbe5330d421f4d300b5e
- Reports/willow-mark-20261221/baseline.cs.txt  e5abd24b5eed26b121c9aef92620aece593303322aa259af48af9ede3415c318
- Reports/willow-mark-20261221/verify.py  c5fe47c2b45853efe7f3ca725f0eca855b9a9f5f69c3c8e813df39a31103dad8
- Reports/willow-mark-20261221/evidence.json  4217adfb6a7c0f3703fc81337c8e0e72270a9c57ef0f05bc9e2340383f19c5bf
- Reports/willow-mark-20261221/before-identity.tsv  26e302194a3eb7ce09ca868e9188e655ca412d5cf161c0fadf60907499b00855
- Reports/willow-mark-20261221/after-identity.tsv  9a349d221a421d9a4d221416c509dc8eda535b2fc2f5984bd02d96b62bf0df93
- Reports/willow-mark-20261221/after-jump.tsv  9f7768e126c2e54a7c4dfa9fb3ffea50a224931e68de6528dcc59bb4020cf563
- Reports/willow-mark-20261221/before-jump.tsv  446618f727800227f928f416ba453b9df9df241e298c9b629af5a07375d7c401
- Reports/willow-mark-20261221/before.tsv  1dfbe0ae6f1646aa9937df134234064d9bcd850297b34d7330bcb2311999a787
- Reports/willow-mark-20261221/after.tsv  a640bc524a9d4b4f59be99c650df36698292dc1b0fcbbc18446074994872c147
- Reports/willow-mark-20261221/pairs.tsv  c53150889fa06f45f36249eb17c126354ee9faf5f5404661c306b7fdef69d3bd
- Reports/willow-mark-20261221/pairs.json  c46a7a3399e8f2dd0cba28c19ae049b1484733e93e906db0ffe891a4f187f3c6
- Reports/willow-mark-20261221/result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/willow-mark-20261221/loss.tsv  802372bbbfc7b488542ab2da91afa4b39cfd74dff0037eff3a74d70f28d244bb
- Reports/willow-mark-20261221/sequence.png  f1c164921d147d17b50b21d58a0a0ada355335bb69ee81a5fd0e3f87b8f4606a
- Reports/willow-mark-20261221/willow-motion.txt  1a12326242b9e2c62db05e82a7de37da8dae9375792573dfe000861b3b953f3c
- Reports/willow-mark-20261221/before-mark.tsv  54ef1d2d6a274491baa1d9b876c85f45e4deb70f7b87ded5a993638a8ef7bf03
- Reports/willow-mark-20261221/after-mark.tsv  da84a7f2c1c1978b873b43198745848b090f8f2c18c4fe26f5a1eb1e6b7c6d45
- Reports/willow-mark-20261221/comparison.png  066bea248a7097b1fbd67ce12aecef7b71a05674722de29ee9ffced2c96d6fb6
