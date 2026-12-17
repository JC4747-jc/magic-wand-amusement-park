# 四季树 D · 秋风与银杏叶

基于 mr/jc 1f43a9725467f70fb398890ff24e756038741ddf。落叶改用拟合高度和世界空间风向，沿树冠分散，约 2.4 秒内错峰翻飞、落下和回收。秋季共用带叶柄和折痕的 32 顶点扇叶，春夏保留原叶形，冬季停发。复用 32 个对象，秋季最多 24 片。未改打人柳的施法或轨迹。

[秋风 29 帧](gust.apng) · [冬季同一手势](winter-gust.png) · [检查结果](evidence.json)

- 保存的 ParkTree 原接收器回放同一公开 Miti360 标定双目对及空帧，140 次 PICF 回复，姿态、0.6 m 树高与手势为测试输入。视图显示离线调试状态，左下 UI 有截断。未验证从 Bridge 按钮进入、独立识别率、Android 或头显。上个 APK 不含此改动。
- [两次 D](gesture-timing.txt) 各派发一次。秋季 [5 个枝条与 24 片叶](gust-motion.txt) 在相隔 0.248 秒的采样间均移动。[fall.txt](fall.txt) 依次为帧号、施法后秒数、活动对象数、相对树底平均高度和水平跨度（米）。高度从 0.438 降至 0.003 米，包括缩至零的待回收对象。APNG 逐帧回读一致，抽看第 18 帧。冬季分支摆动，零活动叶片，目检树冠仍留少量橙叶（覆盖参数 0.025）。两次阵风均回稳、撤销。另测 A 切换、B 眨眼、C 四季循环及中断重置。
- 本机 Reports/gust-20261218/v3.ps1，原日志 Reports/public-tree-miti360-hci-20261122/gust-20261218-v3。仅在隔离工程给 Assets/Editor/HciSeasonTreeChecks.cs 使用 replay.patch 及 Tools/Miti360TreeHciReplay.cs。核对 1,856 项输入和 6 个回放文件，恢复 43 项。最低采样可用内存 5.04 GiB。
- 另核对旧 8 案例 32 项表的桌面和识别链接，19 份不同文件摘要匹配。历史材料不代表本版本全量复验。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  b761ff3abc5cc3130d8445a3d0ca6dd45e702ac03097cb04f45fd213ca22aee4
- Assets/Scripts/MagicMR/ParkFeedbackMeshes.cs  5bb146dbcfbf527027dea5cb1947b6f41b64dba3aeebe519b06e0171e0ea53c2
- Tools/Miti360TreeHciReplay.cs  52c44a5215810e579511f8ef0136fa6e46d8ccbc0f2221f4a495775a7871d71a
- Reports/gust-20261218/gust.apng  22307d9dd8ad1fb0d63184686cce05325a4706eb938c8b0dc7655dadeb12321f
- Reports/gust-20261218/evidence.json  986ab8c1c447fa674540861b61a5ee235596b2aa29132f9c5b3debc4cb7f5ec7
- Reports/gust-20261218/fall.txt  13daca8853a5f171f27a224e5e0e3108fd4b78fa4e3735e34c55944f97f025a8
- Reports/gust-20261218/gesture-timing.txt  a1e0b8872a14c7e1908bbe86b148ccc46398b64088c96fb3c5098690135a1b4f
- Reports/gust-20261218/gust-motion.txt  4f9b1649eabc7e1dcc32eeea8956c4f1b692b0d1ee4812476e92261ae9255d40
- Reports/gust-20261218/winter-gust.txt  2a6519d92d64d0312179c19fc127fb78740d4e2fecc45f37d56dfbfd745ea405
- Reports/gust-20261218/winter-gust.png  dcba6739b2fdeff315327b3355cf8d0a33b777e6818d9212ad6191f079cc1189
- Reports/gust-20261218/public-picf-chain.txt  c3ff7d4fddc2f7250a14daa0408a3dc9d123552fe2d407fa363cc2f1188d3c9d
- Reports/gust-20261218/result.txt  d5c00de22bedf6ab41ca4cca8bf951a85313921d0f36a3f6b422929388bdeb2d
- Reports/gust-20261218/replay.patch  36af59d7d1de30d504496f9d1c87b501fb7e4f3b28d4d2ecc82f3e6badb386d2
