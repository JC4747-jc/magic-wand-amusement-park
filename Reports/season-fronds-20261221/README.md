# 四季树共享着色器回归

保存场景 ParkTree。使用合成手势、手工模拟定位和固定机位。基线 e31edf7694d74225141215df7f4b2251f2f6d864 与新版 93da80ac6869297c379a11359cd2ed5ae0329e9a 各核对 1860 个 Git 输入，隔离项目已核对恢复 1840 项。仅替换树脚本和叶片着色器。两次最低可用内存采样分别为 4.07 和 4.22 GiB。

![新版四季与阵风](seasons.png)

已查看新版八格图。上排自然春、卡通春、夏、秋。下排为两次阵风采样、冬、回春。叶片遮罩分组记录完全一致。六张非阵风画面的 800×800 原图上方 500 行 RGB 均一致。其余差异位于眼睛与地面光圈高度，秋季整图有 698 个像素不同。阵风没有锁相，使用实际运动记录比对。两版均有 24 片落叶移动，活动枝条分别为 4 和 3 根，风停复位、撤销与重置通过。

本地日志在 Reports/tree-effect-review-20261120 下的 season-fronds-20261221-SeasonTree-v1 和 v2 运行目录。原图保留在隔离项目 .codex-tmp/hci-season-tree- 加运行目录名。非真实识别或头显验收。Android 新包待验。

## SHA256

- Reports/season-fronds-20261221/run.ps1  ac2194701cf1efa435494132bd4d7f75c647dde6ef666921dad64bd06e2f698e
- Reports/season-fronds-20261221/verify.py  b126b92a6ce3a80973d4f737ef6dd9e6f7156f7bfb9cadd7de08b7c0263aec1c
- Reports/season-fronds-20261221/verify_inputs.py  073a1961586ee3742c8aaf1d01f3e03e381bd671e79626f09559c23b834aabee
- Reports/season-fronds-20261221/evidence.json  b021b5edd0ff31d7ba5308b4422597203768fad3bf844860997b5a5346a54c2c
- Reports/season-fronds-20261221/seasons.png  4358344e4399ff7fa40ba8c39e21103e6d57309345e38f9ddd85ce27eb18598b
- Reports/season-fronds-20261221/1NaturalTreeLeaves.shader.txt  b4329e327fc1a1fca099b22c324e7f340323477fc1f5148f44f2dfd384235cee
- Reports/season-fronds-20261221/1ParkActor.NaturalTrees.cs.txt  3ab05b406e48e9f8b2cb6450432557d45586fe5aa37c6473cab9d5a88c48ac6e
- Reports/season-fronds-20261221/1-result.txt  1ca8186c4a0abcde33d3de3879792d74393eac7026b14d0704638962dc9ab564
- Reports/season-fronds-20261221/1-leaf-mask-groups.txt  1fbf7b45647fe1838df2b72f2ab6fc1e5891a80f175880a54beb74b7ba7dac9b
- Reports/season-fronds-20261221/1-gust-motion.txt  39bd2275dd2b98bcfcd8ad02b35abd2043304838425d9056e14b804b3269ec44
- Reports/season-fronds-20261221/1-season-wrap.txt  4169d2ca521282ed653cb4107d3e8004f7f16c69f8a334afefbcb75471e0f090
- Reports/season-fronds-20261221/1-gesture-timing.txt  afaf5c3d5dffbbcd1a606c60dff624b83dc97b5b352ac5ee78be1c4c355c3abb
- Reports/season-fronds-20261221/2NaturalTreeLeaves.shader.txt  d4f5c349c23237d2f6608c5a3d1ead1e12bdcca7ed46f6f0241ab846034a5c9c
- Reports/season-fronds-20261221/2ParkActor.NaturalTrees.cs.txt  d60fe9695e3376a9f0f52a7758bb1ecd679afcd9e54c72e4110e71ba1b842b72
- Reports/season-fronds-20261221/2-result.txt  1ca8186c4a0abcde33d3de3879792d74393eac7026b14d0704638962dc9ab564
- Reports/season-fronds-20261221/2-leaf-mask-groups.txt  1fbf7b45647fe1838df2b72f2ab6fc1e5891a80f175880a54beb74b7ba7dac9b
- Reports/season-fronds-20261221/2-gust-motion.txt  4f314fbf1ea15f2b2b7594a3584c5e04131c7a0065a8139d6c20948499a6171a
- Reports/season-fronds-20261221/2-season-wrap.txt  4169d2ca521282ed653cb4107d3e8004f7f16c69f8a334afefbcb75471e0f090
- Reports/season-fronds-20261221/2-gesture-timing.txt  39e817da2b57472f29d38f44be9386174d2c07b3a809a4b9d5a456af21aefef1
