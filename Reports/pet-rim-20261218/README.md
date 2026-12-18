# 宠物漫画描边

2026-12-18 08:27 +08，来源 mr/jc 4ddb2fb2595e2cc6b556f3b065fb36d05eb0e1b1。保留单层轮廓网格、骨骼和猫狗不同绕序。沿视图左上方向绘制浅蓝边光，背侧保留墨色。默认宽度 2.5 毫米，透视深度 1 至 2.6 米之间按比例增加，上限 6.5 毫米。扩展蒙皮轮廓包围盒。正交视角保持原宽度。

[原版](../dog-view-20261218/main-Appearance.png)与[新版](main-Appearance.png)同为 1024 方图，视场角 60°，锚点深度 2.270 米。区域 [406,480) × [635,814) 中 B>125、B−R>75、G>100、B−G>10 的像素从 0 增至 410。仅衡量蓝色高光。已看新版远景、[梦境](main-Agency.png)、[猫近景](Cat-01-manga.png)和[犬步态](Dog-03-manga-walk-motion.png)，五官和肢体仍可辨，猫整体偏暗。

两次有界运行核实相同 1858+8 输入和原文件恢复。BridgeStereoFusion 到 ParkPet，犬 147–149 三帧循环，CPU YOLOv8n 45 次回包同一 ID。合成手势四效、失跟、恢复和重置通过。独立 ParkPet 虚拟猫狗近景、轮廓跟随、步行、撤销和重置通过，同帧暗边像素复算猫 1644、犬 783。最低采样可用 RAM 分别 4.31 和 5.33 GiB。未检验真实猫检测、实景透视、Android 及 PICO 双目。

## SHA256

- Assets/Resources/MagicMR/PetOutline.shader  1b7cf72d82d4157f106ca00fee0803f2daa538f5172de4f8fbc76dc308cb6ccb
- Assets/Scripts/MagicMR/NaturalPetOutline.cs  b209065739839b9579c9d225684978571b4f59cf1d72fea3e4bcfef2af010e80
- Reports/pet-rim-20261218/main-Appearance.png  d61eed0a1cf9fc042a5dd32cf50d53383f90579335541d2180d5aaafa8b87cb1
- Reports/pet-rim-20261218/main-Agency.png  118326735839e768014acfacb1a0a8f3ba60ecaed871e0a6c162f6d517ee21ab
- Reports/pet-rim-20261218/Cat-01-manga.png  ae02e75ffa01552b0985023ea1b1b802d2f6b5ad9812a91a4897e91eaba6a744
- Reports/pet-rim-20261218/Dog-03-manga-walk-motion.png  185365e36ab09ee9ac437ccef9f32afc1d9cd006d3453431f1fe25ecbfffb3f9
- Reports/pet-rim-20261218/trace.txt  d1d1c3e356cd7893768f074b34e0afd33d8f61f8836ac28bcbadc2bd86f51db4
- Reports/pet-rim-20261218/checks.json  35002533a7ed04ca8d09fe467b9b6a05ff833dace0611af4be3b2e72dee01f21
