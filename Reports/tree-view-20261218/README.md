# 四季树与魔法垂柳 · 主相机下的定位和动作

来源 mr/jc e93b42a9c93bdca499dd9cb1365ff94c6a7da5e9，2026-12-18 +08。只改测试适配器。旧回放以头位绕 Y 旋转 180° 修正深度，图片水平和竖直方向同时反转。现以主相机作为头位，沿用 StereoIntegrationChecks 模拟光轴绕 X 旋转 180°。用相机的右、上、前三个轴独立反算图像坐标。原检测中心 (353.876,223.966)，回投 (354,224)，偏差 0.129 像素来自中心取整。这项检查仅验证坐标约定，不衡量检测或设备定位精度。

- 两次都从保存的 BridgeStereoFusion 按钮进入 ParkTree。公共 Miti360 双目图像重复输入，原接收器回放 140 和 95 条已录 YOLO 回包。实时硬件循环停用，截图显示离线。头位、手部和 0.6 米尺寸校准均为模拟。无 PICO 或实时模型验收。
- [春季](selected.png) · [起风](wind.png) · [落叶](fall.png) · [冬季](winter.png)。主相机 1024 方图及 16∶9 投影检查。24 片叶子中心均在菜单右侧，约 0.268 秒内全部移动，最大位移约 5.4 厘米。部分叶片与树冠颜色接近，不能逐片辨认。冬季无活动叶片。
- [树干印记](scar.png) · [宝箱](chest.png)。枝条横扫、印记呼吸、开箱、撤销和复位通过。六张主视图均已查看。当前距离下印记偏小，宝箱与金币在深色背景上对比不足，仍需优化。
- [原始数值及哈希](evidence.json)。本地 v1.ps1 与 willow.ps1，分别复原 43 项。两次均匹配 Android 清单中 1,853 项，替换一个 Editor 测试并增加适配器和 meta。隔离测试先给 Assets/Editor/HciSeasonTreeChecks.cs 应用 tree.patch，垂柳再叠加 willow.patch。未改变生产场景及设备参数。

## SHA256

- Tools/Miti360TreeHciReplay.cs  62b757b2a0d3dcff228df3a49f97859f6f4965787cafd5e7ce3f23b5250a0036
- Reports/tree-view-20261218/selected.png  32e5591581fc46cdbade1d65625b16c4642917bb79cbd7317477c522ea2c7cbb
- Reports/tree-view-20261218/wind.png  7946890cbd444b2eba46cf6556ae1f3769c14295925566cb0ff312dae6d9d599
- Reports/tree-view-20261218/fall.png  65d368095efe068388b24fe81c0d43b3905a2a83b01de86c6fb86ee45e9019d9
- Reports/tree-view-20261218/winter.png  48d2dad19f5fbc20a32d126492b6f31ace1eaf4a3032bdf2f5a015ecbe8e3917
- Reports/tree-view-20261218/scar.png  ffd929f965b76b00c46938c900dbf047f2270ca624f651efc1eb650f47e1856f
- Reports/tree-view-20261218/chest.png  5122e972e5b7d8e6a9d51b8dafbba15caacf53b12967c1fae259ebc379565b11
- Reports/tree-view-20261218/tree.patch  e204236063a8a9a47478a1cbbb431bfe964e0de7cad8bd0ac4a6f96ad68922cc
- Reports/tree-view-20261218/willow.patch  8a9d7396ea0f8ef0709090816c0e6999a6f29a8154144e4631714d8c07a64ef8
- Reports/tree-view-20261218/evidence.json  c22e3c8cdda28a5d9cf4d33d771606340da12b116c2273fa48cd0cabdc5918c2
