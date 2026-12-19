# 从 Bridge 的 Tree 按钮进入两种树木体验

2026-12-20，来源 mr/jc 38c92eb7c91c407163cbef4f5ea37463dadf2876。只改编辑器验证。先打开 BridgeStereoFusion，检查原定位器并调用 Tree 按钮的 onClick。进入 ParkTree 后检查共享界面、tree 模式、发送器、传输和接收器绑定以及非模拟状态。两次独立启动，每次 1860 项输入，53 项临时差异还原。

- 四季树 139 条录制回包。合成手势覆盖外观、唤醒、四季与阵风，秋季 24 叶运动，冬季无叶。最低采样可用内存 5.25 GiB。
- 打人柳 95 条录制回包。合成手势覆盖暗色树冠、枝条挥动与恢复、树疤明暗和解封宝箱。最低采样可用内存 5.88 GiB。
- 两组均在第三帧确认目标，模拟点捏后选中，空帧丢失，第八帧重新跟踪同一实例。桌面适配器在检查绑定后关闭自动采集，直接调用原接收器 Receive，输入为重复的公开 Miti360 标定双目图与已有 YOLO 回复。只验证平移，姿态、树高与手为合成输入。没有现场 TCP 推理、真实手势、Android 或 PICO 验收。ADB 无设备。

![四季树](season.jpg)
![打人柳](willow.jpg)

抽看两组各四帧。检查相机下菜单遮挡树干下部，打人柳暗色树冠对比度不足。未判定美术通过。运行依赖本地隔离工程、Miti360 夹具和历史清单，run.ps1 的 -Willow 选择打人柳，verify.py 核对两次运行。

## SHA256

- Reports/bridge-canopy-20261220/verify.py  4de5d9b097c6be0bffa2a476a9951724317c7c0214f11ec78b764cc8fffdb1c7
- Reports/bridge-canopy-20261220/run.ps1  f17ab65145fc4939809eff8421e7d32d304b3f64297415a07cedd14a2c74052b
- Reports/bridge-canopy-20261220/winter.cs  dd31cd3c99ef6b4106bb045b31971cb19a8bf22164da23599652376d90d2966a
- Reports/bridge-canopy-20261220/season.jpg  9b5a404fb2f1bee2c62ca1bf7e52b4aa503e445a01bb57255cf7e7973bcae930
- Reports/bridge-canopy-20261220/season-route.txt  2a20c20f32fb4f201dcacf5617ac5753c00c0a8bbfdc7db59e926ea8626578d2
- Reports/bridge-canopy-20261220/season-public-picf-chain.txt  5a9e11d362943814bbcfe7928b37b8f704b3a9de6c54b6f8f1a4a22fb69d788c
- Reports/bridge-canopy-20261220/season-gesture-timing.txt  f6ee45f3cb6f5a9542d7a7f0616a6a4d47f70ad1f332a1103cd3ef396d944868
- Reports/bridge-canopy-20261220/season-result.txt  d5c00de22bedf6ab41ca4cca8bf951a85313921d0f36a3f6b422929388bdeb2d
- Reports/bridge-canopy-20261220/willow.jpg  61a567fcf41caa3e669b473f84f16fc246f30587434edc4d89ffc1da3e1b6691
- Reports/bridge-canopy-20261220/willow-route.txt  2a20c20f32fb4f201dcacf5617ac5753c00c0a8bbfdc7db59e926ea8626578d2
- Reports/bridge-canopy-20261220/willow-public-picf-chain.txt  62fc3ade84737aba2e3e04a99af971dbe357bf126a86fdf493f0268da779d9a5
- Reports/bridge-canopy-20261220/willow-gesture-timing.txt  154ab539cd927ebad00743050a82b968a098caae891dd5f325190716088f0038
- Reports/bridge-canopy-20261220/willow-result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/bridge-canopy-20261220/evidence.json  6e4457ed9d4eafc3cb2bfc29432de8851734a709c2ae3b2c878b6d51cf3dbb86
