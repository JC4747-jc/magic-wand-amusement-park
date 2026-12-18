# 猫毛色与主相机回放

2026-12-18 08:33 +08，来源 mr/jc eca407b4733b20fd16bc817ef38e92dd70c650aa。Bicolor Cat（kenchoo，原猫 guillaume bolis，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，[来源](https://sketchfab.com/3d-models/bicolor-cat-e623a618ca344a8393d7ba4d63ec23cf)）仅调整 cat_diffuse 材质，复用毛色贴图提供弱自发光。保留原网格、骨骼、法线和独立眼材质。已看[原版](old.png)、[新版](new.png)、[梦境](main-Agency.png)、[奖励](main-Deconstruction.png)。800×600 近景背部区域 [335,408) × [223,279) 灰度均值从 59.69 升至 93.44。带界面主相机 1024 方图，深度约 2.6 米。

BridgeStereoFusion → ParkPet，Total-Recon 180–182 循环。既有 f425 预览中 YOLOv8n 三次都判犬。默认权重保持不变。本轮仅用本机 YOLO11s 候选，未发布权重。v5 核对 1858+8 输入，恢复原文件。38 回包含冷启动，猫 ID 稳定，最低置信度 0.649。合成手四效各一次，失跟预览恢复、三帧重获、重置通过。最低采样可用内存 4.17 GiB。

v1 为补光前基线。v2 画圈未触发，缺当时采样记录，原因未定。v3 在 Unity 启动前被内存门槛拦截。改为有界 Unity 启动后加载服务，记录合成手势采样。v4 24 段画圈通过，v5 恢复原 32 段通过，35 样本最大间隔 45 ms，生产手势阈值不变。仍待多场景泛化、真手、Android 和 PICO 验证。

## SHA256

- Assets/ThirdParty/NaturalPets/BicolorCat/cat_diffuse.mat  d2543acb6f7647f2cb825cd4eded12d4429666489d9d64bfb5f9d9472964b043
- Assets/Editor/PetLiveRecognitionMetric.cs  08f31d418cb443fe051ea7b3ce63ee613200113852ee4be682a049677ee33660
- Reports/cat-view-20261218/old.png  0aa5d8614b35f7b8e0fb59030a856ddd953a1968ea871fad0ff39c73efc8ffe9
- Reports/cat-view-20261218/new.png  9796db89feff908bc18035b4147c4ac8755b5b83adbe1352acfa54498a9dc305
- Reports/cat-view-20261218/main-Agency.png  304d8ddf33efe78deb1d343161c9cf5f0e3364883b4624dab938f06670445018
- Reports/cat-view-20261218/main-Deconstruction.png  f15e315d265be235fd9e8eab4b0f4e1ccecb43942053a64735787536970a24cd
- Reports/cat-view-20261218/trace.txt  5ac255e35e78327b6e944405f1d8a60dd2325fb2debbe67f838820837fc96d8b
- Reports/cat-view-20261218/checks.json  e2b5e40382dedb900b7e53cf9b1f227f26d167eee00820beaaf6f2f612ac9062
