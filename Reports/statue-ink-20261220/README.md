# 石像 C · 卷轴墨色与换章

2026-12-20，来源 mr/jc 3e5ee4e1dcde9a067d6c2de020233affbc2b5107。保留原 0.6 秒展开、4 秒一章、故事、来源与锚点。标题和正文在换章前 0.18 秒淡出，换章后 0.24 秒淡入，末章保留。来源不随章节消隐。

![左旧右新，正面局部](comparison.png)

[人形](Statue.gif) 与 [青铜兽](BronzeBeast.gif) 为指定时间采样的五帧慢放，另经实际计时验证章节推进。[四视角](views.png) 保留界面。远景文字仍小，人形透视左侧有界面边缘。正面局部灰度第 1 百分位由 92 降至 26，来源区域五帧像素相同。两模型 800 像素遮罩的八个间距与 11 月 20 日完全一致，最小 30 像素。r1 遮罩左边混入 UI，r2 只在生成几何遮罩时关闭 Canvas 并恢复。

11 月 20 日原始 PASS、44 项及 3 份运行记录已复核。历史源码两项按父提交核验，当前变更为 ParkActor.StatueNarrative.cs 和 HciStatueNarrativeChecks.cs。原始记录不代表现版已打包。

本机按 android-stars-20261220 的 checkoutBase 用 run.ps1 -Checkout 检出路径 -Run，另叠加上次出租屋及本次两文件。重跑换编号。verify.py 用本机历史与本轮采样、输入及日志核对 1858 项输入、暂存还原、布局和文字。最低采样可用内存 5.619 GiB。保存的 ParkStatue 虚拟目标、合成 A/B/C 手势，非生产识别回放。未验语音听感、Android 或 PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.StatueNarrative.cs  56679e5de29696f33a01d985465234970047aab393b6dcd63561b6ac190b2c62
- Assets/Editor/HciStatueNarrativeChecks.cs  462426d090e61592838cfdab6b189e54b4ab66145bdcf07cafc94089f5d6a3a1
- Reports/statue-ink-20261220/run.ps1  28619771fe3402dc9a7f9ba90c2f90b86114686b5b53b142d41a3b5f2e2e2479
- Reports/statue-ink-20261220/verify.py  d57746646bb6b8695c55f3c6d927d3130c4d21415ed1472a138e3efd94ef7f44
- Reports/statue-ink-20261220/views.png  71175d56183af8f4ca95349a076d22104c2926039f4074bdc76b85ad117b002b
- Reports/statue-ink-20261220/comparison.png  0b2e1aa1022741f80d17005c2b21a8d27753a22887f75f2ab0a4be358a8bbc15
- Reports/statue-ink-20261220/fade.png  2c3489f2290bb0646ebeabb2684fafe65ee67a7152d8d3296c43af6dc2852bbf
- Reports/statue-ink-20261220/Statue.gif  bdb5acad63b31f1562cf2cf121e5e971d45f90e1154c5fdb47946c83a9d02e44
- Reports/statue-ink-20261220/BronzeBeast.gif  f2c32df4a4804ee105262cf11426fd814e8880db328f1dad629f1f4d1d261158
- Reports/statue-ink-20261220/result.txt  dcf544cdcf23722608130234548a9215e337312573cd904bec9d3021be65360b
- Reports/statue-ink-20261220/layout.csv  eea0d2c7fe70821d858eb39961bdff96192b8c74413fa3805c1f9c182d8924d1
- Reports/statue-ink-20261220/manifest.json  a742f1974a50977cf7a7dc96a49300bedaef8b96c93406ac6d84ffda54bcc273
