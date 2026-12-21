# 采集卡牌亮相与弧线入袋

源 mr/jc fc1e805c9c8b399363ea79596e7cdf6d7a20d929。下载 [单文件预览](preview.html) 后用浏览器打开，选择桌面或 Sample，拖动时间轴、左右键逐帧。Unity 编辑器以 640×480 记录卡牌中心、缩放和转角。旧版与新版各按归一化时间取最近的 91 个采样点，使用实际截图纹理和背包图标重绘。倾角按动作方向显示；背景、辅助线为预览添加。[五个位置对比](flight.png) 是按位移取样的 UI 纹理示意。均非头显录像。

## 改动与测量

- CaptureTo2D 在原半秒展示内用 0.26 秒展开回正，随后用一秒沿弧线加减速、倾斜和收拢，跟踪图标矩形中心。复位同时恢复旋转和缩放。桌面背包轴心在右下，旧终点误差 22.63 像素，新版采样误差 0，轨迹最高比直线高 57.43 像素。
- SampleScene 的 256 方形截图由 256×384 改为等比显示。背包轴心在中心，原先下、右各裁掉 10 像素，调整静态位置后均内留 16 像素，飞行时背包保持固定。最高比直线高 51.48 像素。

## 验证范围

隔离工程复用 android-awake-20261221 清单，覆盖上版入口与生成器，临时替换编辑器检查，base2 和 arc 仅上述两项运行输入有变化。最初 GetMesh 重载无法编译，改无参后 UI 空白，两次均弃用。改以 UI 的屏幕角点和纹理单独绘制，新旧各两个场景均重新跑完。run.ps1 指定现有 Checkout、Run 和独立 Tag，Sample 开关切换场景。verify.py 依赖本机四次记录，生成临时 motion.js 并嵌入预览。Edge 离线加载、切换、拖动、方向键、重置与播放终点已做脚本检查。

实际 TryCapture 调用、相机目标未裁切、纹理非空、重复拒绝、暂停时间下飞行、0.88 秒中断复位、禁用恢复及切换目标通过。桌面用实际按钮回调，Sample 用复位 API。采样最低可用内存 4.25 GiB 以上，隔离 1840 项已恢复。[测量与哈希](evidence.json)。方块仍为测试物。未验证实体点击、真实 AR 图像、PICO 或新版 Android。

## SHA256

- Assets/CaptureTo2D.cs  5932d612670bd32f45d39f029c74e95437bf119e80c6ef3f4ba0bd1f6dbbddc6
- Assets/Scenes/SampleScene.unity  3dfea12810f3542f6b53037283f33cd11f7c95407710c71285635aceec1e970c
- Reports/capture-arc-20261221/evidence.json  bc69658cbb476452992b909a6b2eae4c2efd37ff41544226106a73c02955207f
- Reports/capture-arc-20261221/flight.png  2712c5aaf82643a5679bf6f44c0cc8e25973bbd74d3676fa277372726194a08f
- Reports/capture-arc-20261221/player.html  de77b45e23423a6f49882efd74933370554e10aac6ec2bacd6b296f5d07430b7
- Reports/capture-arc-20261221/preview.html  d444ba0191f6a8ed0d3ba16fce9d6df2a541eadac3993a2d73a6d92832b733b7
- Reports/capture-arc-20261221/Replay.cs.txt  9595e18d22d9ffc6da89d49deeb8d7181427aa8d807f890213f8fa65c5b7da42
- Reports/capture-arc-20261221/run.ps1  6d1d26dd3d281f8fca4bab2f4a65dcce126a02dc158e1ab528d97cc092f1123f
- Reports/capture-arc-20261221/sheet.ps1  857fb91a9fdbadab6bcd92079a5ab49bbe204a684129598f767b94ea6cfb1af0
- Reports/capture-arc-20261221/verify.py  899c50d90976c383c4b776dfeefd7d70f8080a6ebb8c60dae57799aee29637ea
