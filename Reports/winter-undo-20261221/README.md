# 四季树 · 季节过渡期间的阵风和撤销

来源 040c63d77512b7a5beb22d28be70af9d88b8305a。四季树现在按 C 已选定的季节决定 D 释放的叶片种类和数量，并记录这个季节作为撤销返回点。渲染仍按原速度过渡。打人柳和其他场景沿用原粒子参数。

|实测项目|r2 旧版|r3 修复|
|---|---|---|
|握拳张开时季节进度|0.6833|0.6808|
|冬季飞叶|[24 片](season2-06-winter.png)|[0 片](season3-06-winter.png)|
|撤销后季节进度|0.6833|0.75|
|撤销后树冠覆盖参数|[19.61%](season2-undo-winter.png)|[2.50%](season3-undo-winter.png)|

已查看以上四图及[春季恢复](season3-spring-mid.png)。正交检查相机中左下菜单仍遮住树干底部。r1 在冬季飞叶检查处停止，r2 和 r3 将断言延后至撤销后，1860 项输入仅 ParkActor.cs 不同。r3 四次 D 各触发一次，冬季枝条摆动后复位，春季每次取样 16 花瓣和 8 叶，夏季 24 叶。运行结束核对 1840 项还原。

BridgeStereoFusion 保存入口、公开 Miti360 固定双目图、研究用树模型和模拟手。r3 收到 234 条 CPU YOLO 回包，服务采样最低可用内存 3.313 GiB。未部署模型，未验证 Android 或 PICO。本地按 live.py season 3 和 verify.py 3 检查，依赖原始运行目录与隔离工程。旧版对照 actor-before.txt 取父提交的 ParkActor.cs 原始字节，保留既有运行编号。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  69886d7343b6c7ed7a2fe195b67ea53757bbcd9d75f2636abe113bb2068c1c5e
- Reports/winter-undo-20261221/live.py  abf3019338ab11ba970b72b66ef298476824eede22721128988281afbe1ad135
- Reports/winter-undo-20261221/run.ps1  9e94f58d8bd0dc98d3184ee1316a28a89604cf236f99e542a65f580dcf38eaec
- Reports/winter-undo-20261221/verify.py  1a1b5c1219f92eb7b8faaca4b198c424ba28ed09db590cdfe6d380b7385a5093
- Reports/winter-undo-20261221/TreeLive.cs.txt  5a7f06d404913c4eaf54d2701526dd0beaf094999e8c878e66d93d281dc5dcd5
- Reports/winter-undo-20261221/winter.cs  14eafdfe1fa23598e4d1dabb1def024d7eebf22032dc0d9f5a8a75f556cbf6e4
- Reports/winter-undo-20261221/evidence.json  03115fec264e95e75e627aa4515c13d64b176fa64ffaadd22c759e13ada4b8e4
- Reports/winter-undo-20261221/season2-06-winter.png  19d899ff98ee028ae98747b343df2c0bc7e8da60bf61404c27d5ede257b58b75
- Reports/winter-undo-20261221/season3-06-winter.png  8a3f3352208cfd206575b0ac759db712fcd8343d3a667a42a4eafd39a0f2cdd7
- Reports/winter-undo-20261221/season2-undo-winter.png  606a13f56ac792ae793674978e73dbb163803923965950f72bf4fcc2d0484db5
- Reports/winter-undo-20261221/season3-undo-winter.png  fae3ffc73c13b570e4435cc703c3678dd4349fa4d0943c6628c46fd10a932a6b
- Reports/winter-undo-20261221/season2-early.txt  0cfa04a6c2da2ec586fb7e79067dd409d4b8fbd839ec250eff6fb54496c6caab
- Reports/winter-undo-20261221/season3-early.txt  bc44ddd3c6d556654b27585123bbefa127c1c26006db8c9f10d4cdef96b5583b
- Reports/winter-undo-20261221/season2-result.txt  32b39bed5f89b3e953912196cd17b164817099f9be73e9e1eecf70ca6ae6a92c
- Reports/winter-undo-20261221/season3-result.txt  9d968cf1d21ee45109616ad949d036b26921a3273efc348d3b6d7b17462cb5cd
- Reports/winter-undo-20261221/season3-focus.txt  d8c73ec9cb7be7c5e52cb70b950c827c48c15611a704091a4917eb3b974d0812
- Reports/winter-undo-20261221/season3-gesture-timing.txt  3624d0f6f6da9785ec08a0b223f12ee3920a1735b65ef281e7a0aa94ddaee811
- Reports/winter-undo-20261221/season3-gust-motion.txt  f598f34bda6ad9af996c186afd675e85b4fe8524ddc5957a5c34fcc37032c219
- Reports/winter-undo-20261221/season3-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
- Reports/winter-undo-20261221/season3-spring-mid.png  157f18daa7fd35bd8dcb0eb9f3cc4c6bfcc34b679c337294f629be0a32271677
- Reports/winter-undo-20261221/season3-winter-gust.txt  2a6519d92d64d0312179c19fc127fb78740d4e2fecc45f37d56dfbfd745ea405
- Reports/winter-undo-20261221/season3-foliage.txt  d77b4e6de03be9ac13aff5cbded5a149fe38ee4efd58e52e5d5592783a35bfb6
