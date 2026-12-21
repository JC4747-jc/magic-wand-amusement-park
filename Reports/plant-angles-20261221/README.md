# 让植物生长时的对白避开叶子

2026-12-21，基线 04328552bc3fe4f68ce47b84b04dac061c4291f5。只改 ParkActor.NaturalPlants.cs。每帧从原始放置锚点计算对白位置，按叶冠包围盒顶点投影向画面上方补足间距。用冠顶深度调整面板尺寸，避免俯视时被放大。

![上排原版，下排新版。左至右为唤醒、长成、幼苗](comparison.png)

[查看生长动画](growth.gif)。从 Unity 主相机 960×720 输出中裁出局部，按采样间隔近似播放。已看俯视原帧和上下两排对照。

保存的 ParkPlant 场景，虚拟目标，直接调用维度接口。使用 35 cm 拟合，摄像机距取景中心 1.15 m，俯角 0、35、65 度，方位 0、±60 度。每次改变视角后调用原对白更新，测量底板下沿与烘焙叶片最高投影的垂直差。v1 三种状态共 27 组有 16 组重叠，最差 −83.92 px。v2 同脚本最小间距 15.59 px。v3 固定组最小 15.56 px，另在俯角 65、方位 −60 度采样生长和回退 58 帧，最小 27.68 px。花盆变换不变，清除、撤销及重置断言通过。

[检查记录](evidence.json) 以 android-card 清单为基础，替换植物源文件和 Editor 检查，隔离工程 1840 项还原。run.ps1 的 ab 是复用的运行标签，v1 需基线源文件，v2 与 v3 使用新版。verify.py 需要本机日志和原始采样。未验证手势识别、实景 YOLO、视野边缘、双眼、头显或开花时遮挡。旧 Android 包不含此次修改。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.NaturalPlants.cs  e3942705ec5357de192cf7e90a57b93c69a9468159f0f80c5c257e42584606ff
- Reports/plant-angles-20261221/1-angles.tsv  7a4b5ef4a1fb07bc1ffbdf7db177ee55289e6764cb0b79ffff365deea0378317
- Reports/plant-angles-20261221/1-geometry-samples.txt  018b30f6b03684a4d0e63d40fbaa24fa1ae3d869411df9ff1d0a34992bbd3195
- Reports/plant-angles-20261221/1-result.txt  4a919e92ece77674b66df12ce086ca28cb65d4170d3aa3cec68cf6c696cb533a
- Reports/plant-angles-20261221/2-angles.tsv  b925dd383b443a035ba62c6dd612803fcba7b4e19f49444f58a2f2c90b8942e5
- Reports/plant-angles-20261221/2-geometry-samples.txt  bfdb5b4af4516fba53073f339d798b2434bb0e359a33e4e2a19a44e5a5b96839
- Reports/plant-angles-20261221/2-result.txt  aeba3d7411d483b1544046313f1e20e05bd29619c0ae2cf9e8613f9055f89a77
- Reports/plant-angles-20261221/3-angles.tsv  b4d027ce167d964e3ee2158abd445816ef60e8f55cc1305af76c42785dde818e
- Reports/plant-angles-20261221/3-geometry-samples.txt  f14e8141feea812c147ff024b10d40e4da9b9e468604325a567f88978f3f81ae
- Reports/plant-angles-20261221/3-result.txt  4cd432e3e4e7d773e8cba219b0245fb0ca7153a4a87ac2130da2145b1feb1e71
- Reports/plant-angles-20261221/comparison.png  d850d50b193ed04f91c1c17048fa533101f2a72db77c479e168f5f3fb851591d
- Reports/plant-angles-20261221/evidence.json  da6fcf719844c0b8357b23f7e8261886e9d8f4947615e51742d8abee8cb9c46e
- Reports/plant-angles-20261221/Flow.cs.txt  6e3133ee4115e41c93e14b60fbd98baef935be18943e0cc2ab55d76bfd87179e
- Reports/plant-angles-20261221/growth.gif  6e3beace9b3ba2c6f78e4612d64417f2aba6715e303d0aa35072bfcaaaf6a333
- Reports/plant-angles-20261221/Motion.cs.txt  0a37c3e887d29a3f5dd03b0446426688e13580c6e05abceef606fa33281e89e6
- Reports/plant-angles-20261221/motion.tsv  d57fece2e9fb332fff02513f3f72bc353b4260a9ed01426aafa0b05b398c4274
- Reports/plant-angles-20261221/run.ps1  9109d03e0ced5720ec5ba1a564f429905854416216c6822edb741fe4faf6b653
- Reports/plant-angles-20261221/verify.py  fa43bffd92a27bcdc9a535e2d5db152a5c4eca7c20414491ea454c1c2ca49279
