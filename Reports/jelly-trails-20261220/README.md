# 出租屋 C · 水母触腕流光

2026-12-20，来源 d56c475ebd88bd0c6f5498f9df6e56e4f58aadf2。四条口腕增加粉青交错脉冲，随伞盖节律从根部向末梢传播，随可见度淡入。保留透视、手势、天鹅湖和原模型。主相机取样从 0.6 秒延至 1 秒。

![上排 r1 原版，下排 r4 新版，按时间近似配对](comparison.png)

[主相机局部慢放](main.gif) 的黑底为透明区。约 0.62 秒以后，640 方图中 x 430–489、y 254–299 内最大 RGB 通道超过 135 的平均像素数，r1 为 211.5，r3 为 270.75，r4 为 272.75。平均有亮点的行数分别为 43.38、41.50、41.63。摆动和姿态存在差异，只支持局部增亮，末梢仍有断点。

BridgeStereoFusion → ParkRoom，147 个录制输入文件，模拟头姿和手势。r2 首测失败，C 约 0.25 至 0.42 秒之间湖景和水母进度归零，最终覆盖检查未过，原因未确定。保留失败哈希。补充覆盖量和角落透明度诊断，阈值不变。相同新版着色器 r3、r4 连续通过四效果、过期与同实例恢复，每次 B 28 帧、C 20 帧。r4 菜单外 22794 像素，角落 alpha 为零。未证明首次加载可靠，待冷启动复核。未验在线识别、Android、PICO。

run.ps1 使用既有本地工程、checkout 和唯一轮次编号。保留旧产物，当前编号 r4。verify.py 需原始回放目录，检查通过轮次 1864 项输入、录制绑定、1840 项工程恢复和画面统计。通过轮次最低采样可用内存 3.84 GiB。

## SHA256

- Assets/MagicMR/NaturalJellyfish.shader  6bb0a11b0193e11e4c9fd84504c3aa76951df129e063c319c9de4708142a475e
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  5c0a27509b2f57c4e6281f5695d66dd2d3dde7baa5406d0594c5089789240b93
- Reports/jelly-trails-20261220/run.ps1  894d2f333b933651ebd6990cc3a9f834eb68af2790b47f43727ee0dccb502e5a
- Reports/jelly-trails-20261220/verify.py  fb0fd66e3c341d7555b6b582eb121b3d4943f42f6d001959110cf85582e9d92e
- Reports/jelly-trails-20261220/comparison.png  d09e0ec4a0ed0432c26c5883e04948e4e6f6a46ec14627af7500fd2aa528437c
- Reports/jelly-trails-20261220/main.gif  3a7925c553270311c4593f7ab030a1c5d7cb9656bd67274d137033930235d12a
- Reports/jelly-trails-20261220/result.txt  7959ec1cfc6fec0f682c8703fce3bc34e5104aab09077f25c10eb3b568201f0c
- Reports/jelly-trails-20261220/trace.txt  c7394ac9b483ed46b3ec6b1d45cafc0422fb1b650d7af9e24d5ee49fd95aa98e
- Reports/jelly-trails-20261220/evidence.json  245967c9e2cdda86b3ccedff9522dcb742405646716ac57484ea11f473198a73
