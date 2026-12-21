# 四季树春芽过渡候选

[两种风格前后对照](compare.html) · [九段动作回放](motion.html)。下载后单独打开。对照页 SHA256 72cf10dbefd3d75a4594facde8d670a1bbad593b5a0343aed7d0e863602f2c66。

春花先过渡到嫩绿，再显露夏天的贴图。对比 [自然风](../tree-natural-25b607c5/README.md) 和 [动漫风](../tree-color-25b607c5/README.md) 上轮结果。以 c6bfb29c16abcd1363cbcabf424d6fe92d51c912 为源码基线，替换本目录 ParkActor.NaturalTrees.cs.txt 和 tree-color-25b607c5 的 NaturalTreeLeaves.shader.txt，哈希见 evidence.json。未更新正式 APK。

2026-12-21T20:11:09Z Unity 隔离工程通过 Bridge 菜单进入虚拟测试，共 36 次模拟触发。前 29 次沿用自然风路线，另 7 次重新进入四季树，切换动漫风后完成拟人、四次换季与落叶。motion.tsv 分组 0–3 为自然四季，4 为普通柳枝，5–8 为动漫四季。材质统计初稿误复用自然风索引，修正后按实际组号核对每组计数和八个独立中点。142 帧四季材质的覆盖率、混合量和加权颜色误差均小于 0.00005，柳枝 29 帧完成回位。回放顺序与哈希通过模拟页面测试。

抽看 011、110、114、171。春夏约 53% 进度时，固定树冠区域的绿色通道均值自然风从 48.62 到 64.31，动漫风从 129.86 到 185.45。各季末帧该区域 RGB 均值与上轮一致。自然风依然偏暗，实际透视下的可读性待测。

原机依次运行 verify.py 1、material.py、compare.py 和 node test.cjs。Android 叶片程序待构建后通过上轮 shader.py 及完整验包。未使用真实手势和实时 YOLO，打火机暂停。
