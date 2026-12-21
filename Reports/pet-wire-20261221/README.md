# Unity 宠物回放 · 猫空检定位

2026-12-21 21:04 +08，源 c35623ec835104ffb2bf3679a15671e88b4ce221。生产代码、默认模型和阈值不变。保存的 BridgeStereoFusion → Pet，Unity 编辑器、PC CPU YOLO、Total-Recon 双目与 LiDAR，每物种仅三帧循环，桌面合成头姿及手势。输入继承 pet-track-20261221 r3。tap.py 在接收端记录解码前 JPEG 哈希，前四帧仅存本地。预热重复第 180 帧，第 4 包对应 182。

| occlusion 推理尺寸 | 180 | 181 | 182 |
| --- | --- | --- | --- |
| 640 | .725 | .722 | 空 |
| 736 | .814 | .715 | .502 |
| 800 | .566 | 空 | 空 |

同一批 JPEG 重发 PICF 复现 640 空检。仅在 640-low 诊断服务把置信度阈值降至 .01，182 最高猫分数 .288，低于原服务 .399 及编辑器检查 .5。716 训练候选 640 在 181 空检，11s 第六包定位过期。未放宽正式回放条件。

736 开发候选通过猫 46、犬 48 条回复，各自单一 ID，A/B/C/D、短暂中断后三帧恢复及重置通过。主相机两张奖励图可见完整心形弧，宠物偏小。猫最低 .501766，选尺寸使用了这组三帧，不能视为独立验证。下一步用既有同框、负例及连续录像对照 736 和 640，未做新包及 PICO 验收。

本地依赖同 pet-track-20261221。live.py 参数为 cat 3 fit、cat 3 11s、cat 3 occ736、dog 3 occ736。compare.py 参数为 occlusion-640、occlusion-640-low、occlusion-736、occlusion-800。使用独立空输出目录逐个执行，verify.py 核验本地结果。checks.json 记录源图、权重及日志哈希，未上传原始帧和权重。

![猫](cat-occ736.png)
![狗](dog-occ736.png)

## SHA256

- Reports/pet-wire-20261221/live.py  d8805c94ca6f116fad9933b67084c98762983634ed13a680923c0fb47073d008
- Reports/pet-wire-20261221/tap.py  2adcf0a7edc1ca169a7a4eaa49f3a405984ccccf04d04cb74d2bcc650296f4f2
- Reports/pet-wire-20261221/run.ps1  9785097c6c1ef6dbd309b39b4a11d8810b45c2616b82959d588d16fc2ee0743c
- Reports/pet-wire-20261221/compare.py  beebba61faba74b5a579b0f53726c4131fac136db894c1bf4972f837583ec25a
- Reports/pet-wire-20261221/verify.py  223bd0019baef1d0572de35a04f2015de45683f59331443397528161c335c5b4
- Reports/pet-wire-20261221/checks.json  d0fb8a45fc587b3b2ed42c395f7e229357e4b868bf153d89171ffcf3921a122f
- Reports/pet-wire-20261221/cat-fit.txt  675dc227ab751daa6fc32694307c6f6236529e29c652f3f541ef6a4f29dbbfa4
- Reports/pet-wire-20261221/cat-11s.txt  9ead64d926b7782ba48643e190987d161ca110b6106566761d20a52b84dec630
- Reports/pet-wire-20261221/cat-occ736.txt  79691f79d9dc46eeb840caa0269d08816af0406b588e7cf9b99f98042dd83d99
- Reports/pet-wire-20261221/dog-occ736.txt  1122aec2ff9159b909b63ff3d39ba8a9f048fc657377f535b8bfe1694f942db6
- Reports/pet-wire-20261221/cat-occ736.png  1b2f1e33f9e5e58c9de2ac2205288f9814166dfab20763116b16d6d115601008
- Reports/pet-wire-20261221/dog-occ736.png  328fed20cb553a006d72d77cf905f4a9867d43d5b832dc2a27bd37190a265c9e
