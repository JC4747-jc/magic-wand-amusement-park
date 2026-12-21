# 出租屋 · 掌心到湖面

2026-12-21，父提交 5a448c6cd0f035d7c269b294872b07ef743924cb。照片收束时加宽掌心粒子束，用蓝白色亮纹连接金蓝双环。每颗粒子离手后按各自飞行进度退色，至 58% 恢复原有展开效果。保留 1536 颗粒子、1.85 秒时长、墙面定位与实景透视。未增加房间模型。

![主相机局部，上排原版，下排新版](comparison.png)

[28 帧回放](lake.gif) 按主相机实测采样间隔近似播放，末帧停留。查看了两排对照与[同屏局部](layers.png)。黑色区域对应透视背景。当前模拟头位下水母在右上，触手与天鹅分开。主相机低分辨率下仍可见粒子颗粒感。最大采样间隔 113.7 毫秒出现在空闲到照片出现之间，无法用抽样推断头显帧率。

对照 r2 用 Before.cs.txt 对应父版本，新版 r1 用本次 RoomPhotoTransfer.cs。两组 1864 个输入仅该脚本不同，使用相同水彩避让版本。按最接近的时间抽帧，约 1.18 秒时同一局部青色亮像素从 103 到 263，结束时为 1797 和 1796。统计包括地面，详见 [samples.json](samples.json)。每组展开进度采样单调，完成后粒子为零。

两次从 BridgeStereoFusion 走正式收发、固定教室双目样本、真实 CPU YOLO 和模拟手势与头姿。各 328 个有效回包，椅子识别与空间手动确认分离。两组均完成 17 次动作，含复施、断手、超时与重新选择。隔离工程 1840 项已恢复。新版最低采样可用内存 3.252 GiB。verify.py 与 compare.py 依赖本机原始日志和截图。Android 先前打包版本尚不含本改动，未做 PICO 双眼、真实手势或实景透视验收。

## SHA256

- Assets/Scripts/MagicMR/RoomPhotoTransfer.cs  e06f5eab83b979e3b869d8f8b1ef9fdd1a329d4d24512a6a84c42e84b0a62c10
- Reports/room-lake-20261221/Before.cs.txt  1e53fcf89d3d1642bd7d061f6a7246700ae9e658582d9c1bc3bb737998f22075
- Reports/room-lake-20261221/compare.py  cba54453aaa2e67fcceea6ddc280455e279b1a4c186f91b33135c2913a55927e
- Reports/room-lake-20261221/comparison.png  ce79c961515da2c17bb7af447401f956ccec2bcda424b81a3d63bcd0262907d4
- Reports/room-lake-20261221/lake.gif  aa2ec9a43b9ded584ddeac0e4476b8373183eb5b9a6e5f838a42a285f39752e9
- Reports/room-lake-20261221/layers.png  da1f40ec1db885a64bbe26524e0edb61f5eac3c7db9fa952984c4ccac2c32f22
- Reports/room-lake-20261221/live.py  ff44e77b79307730a311621e1e4e32acb24a3b0a3f736e797baf749677152672
- Reports/room-lake-20261221/room-r1-checks.json  d15e80d39ff84c2c6dbc0d4c9e90ebe4842c0e0c3f49c350dd0e096ee2e86c4c
- Reports/room-lake-20261221/room-r1-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-lake-20261221/room-r1-trace.txt  8f0e8ad64896b3cc593072ee0e0ece17a238e7e047e49df6c087b06980e06461
- Reports/room-lake-20261221/room-r1-room-main.png  aba9752cbab5686b1ca1bf3a6cbba8e184550fa649b2bb6809e904838aa3ff38
- Reports/room-lake-20261221/room-r2-checks.json  d6f788462ab044c0cee4d69c6dc097a7e4468924492691faead4550209dcad57
- Reports/room-lake-20261221/room-r2-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-lake-20261221/room-r2-trace.txt  f0d51cdf3f22fdc1303c6daa0f387e9ee7b97a37367f37bfa51f6af711ef3191
- Reports/room-lake-20261221/run.ps1  dae59fb0feb66202085e46b324bf58b0256a6dadcede53eac90b5c44a8bd37eb
- Reports/room-lake-20261221/samples.json  b1b471a06312bd9bd2ef982959ba7d6cb381600564ba158d9b0c1c9bc92738c1
- Reports/room-lake-20261221/verify.py  fa92880cebe8958fb064531fe3168d9d39df86175baad54311ea7853701c81b8
