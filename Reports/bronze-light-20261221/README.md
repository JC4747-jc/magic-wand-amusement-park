# 青铜兽伸展时的铜色和纹饰

2026-12-21，源 6647758194326dc6d3a9665ed3a61ed5e7cfed6a。随 B 抬头逐步提亮铜色，金色和铜绿纹饰稍早显现。只覆盖三个材质槽，保留瞳孔、共享材质、脚底约束和原时长。动作结束或取消时清除覆盖。

![主相机局部，上原版下新版](comparison.png)

[新版回放](stretch.gif) 按主相机采样间隔近似播放。[重选后的金属材质](metal.png) 关闭了卡通效果。已查看两排对照及金属材质帧，前景花朵仍会挡住部分脚趾。以 960×540 画面中 x635–673、y271–300 的胸前矩形计，约 47% 进度时平均灰度从 59.88 提至 120.07，首尾都是 51.73。此值只比较该取景。

复用 bronze-camera-20261221 v1，最终版 v3 由 run.ps1 在 MAGICMR_TAG=3、Suite ab、Check BronzePlayback 运行。verify.py 核对 1858 项输入、运行结果与恢复后的 1840 个文件，哈希见 evidence.json。Unity 合成 A/B/D、撤销、停止、重置、失追重选及切换通过，检查了材质槽清理。未验证实物 YOLO、真人手势、Android、PICO 或内置 Standard 备用着色器。

## SHA256

- Assets/Scripts/MagicMR/FullBodyBronzeBeast.cs  6f2ce905a5e454ffd1cd2698b73c5f3ff7ea04c541fa45d214d74ed6e316a9d9
- Reports/bronze-light-20261221/1-result.txt  0e749fe96f63c43419ff7067a6de01172dc6d655a465bc26951416bf54f93bf8
- Reports/bronze-light-20261221/1-timing.tsv  3edc7deb1ab74a7d24f390b80a79df280ca0bbc21908e0810c338ecc58ac9b99
- Reports/bronze-light-20261221/3-result.txt  a72834b799c9a9a24d8ae6cc5b94cdcf97ae79a0983606ba919b48674750ea4f
- Reports/bronze-light-20261221/3-timing.tsv  835717c647f8715cda1a0c70a18d552be8be585058d745b04348abc29be278ee
- Reports/bronze-light-20261221/stretch.gif  39587709ea5e24da1464855394110701f0ae8e35bdf4a28164421af6eb46ca02
- Reports/bronze-light-20261221/comparison.png  aa5e8cbbce8c13ee1fa7d1e53be4050b7719c5be13fba2e743b12868fe3af8a5
- Reports/bronze-light-20261221/evidence.json  38337ef84007b4a95a580db2855218492f674482786cee03b2fecb9843ef152e
- Reports/bronze-light-20261221/Playback.cs.txt  2f412de784944618a8b6bda316cc9b7c092df91266601906c322c3b7193ffc72
- Reports/bronze-light-20261221/metal.png  4880ad31e1ef0e8d0517853b633fb8dc25fb94b373b3537a501ea9fc2d6ef049
- Reports/bronze-light-20261221/run.ps1  9e8d74b6d1fdc929a0ce9b07abd6bc31d27e3691e93995af28a4ea474210ad4a
- Reports/bronze-light-20261221/verify.py  41b5bfde83e70b74757e43aa9b1360b6a54a0c15c8f5b1c17a9451aa7ea91db4
