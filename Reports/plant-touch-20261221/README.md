# 指尖触碰花瓣

2026-12-21，来源 mr/jc 8f8921593aac2a188dcf8f932adbe53da909a2c8。相对上次回放只修改 PointFlowerMorph.cs，指尖青蓝至暖白，散开保持金色。发光范围沿用局部半径 0.075，平滑衰减，保留位移算法与粒子预算。

[旧版](../bridge-cooldown-20261221/plant-r1-point-flower-brush-active.png) · [新版](plant-r2-point-flower-brush-active.png) · [释放](point-flower-brush-rest.png)

Unity 编辑器 BridgeStereoFusion 固定双目图，真实 CPU YOLO，模拟头手。r1 在路径分隔符匹配时中止，统一为正斜杠后 live.py plant r2、verify.py plant r2 和 compare.py 通过。核对 1864 项输入及 1840 项恢复。175 回包、右盆 9 次施法，658 条采样间隔最大 87.49 毫秒。可用内存采样最低约 3.63 GiB。

- 实看前后特写及 06、22、35 帧。花冠区域特写青蓝像素 0 → 971，静止均为 0。36 帧固定区域比较见 comparison.json，06 帧 820，22 帧 389，31 至 35 帧无青蓝且无通道差超过 20 的像素。区域和阈值见 compare.py。花盆区域有跨回放差异，未断言整图一致。
- 31 帧有位移，17 帧与散开变形重叠，最大位移 0.02463，2048 粒回位。该检查仅覆盖桌面回放。旧 Android 包未含本改动，PICO 透视可见度和真实手部追踪待验。

## SHA256

- Assets/Scripts/MagicMR/PointFlowerMorph.cs  94ba75f2f89e9107cc61fbf51ab96461f78ad306cae8beded63773e21290f38b
- Reports/plant-touch-20261221/live.py  7a687aba647d71c348a548a0f05d29ab9879ace7fec0e448b8969c6f2af8e9c6
- Reports/plant-touch-20261221/run.ps1  202862df5e0242cd9f0050fb2939ea9f29feff998ee62f64d885b20b1634e2af
- Reports/plant-touch-20261221/verify.py  43e6c11d21c6942a6677cae78c5f5cf11d00c1871da4a0a0b6d82100abbdefee
- Reports/plant-touch-20261221/compare.py  b780ab9b62b018e3710d4edb5a1b40c384731b477529cf7c8cddbfa8aab5d043
- Reports/plant-touch-20261221/comparison.json  303c392fd8be9e4cbb227506eebb684b768ae66c36ab1b9d0984fb2ea15c021f
- Reports/plant-touch-20261221/plant-r2-checks.json  895a55e0de5957ab8b6e07b0eac5b66c959f33c979a5d02c037cb1bead693737
- Reports/plant-touch-20261221/plant-r2-trace.txt  e5583ccbbe57e6c8307f5d29990c8066975fbc2f1944010e68c47c7819e7de1d
- Reports/plant-touch-20261221/plant-r2-result.txt  918c35797194ddcd26c2f8ea97c831c9dc7a979a8f11402939e8bf65657f7285
- Reports/plant-touch-20261221/plant-r2.png  c583d2825c390b9b8cebabd7d691161f47cce1f397ee3fc1cb9a2dd7934ea5f8
- Reports/plant-touch-20261221/plant-r2-point-flower-brush-active.png  56e6f956ca9b62df54e5e11d43f3d2e584282e960c06994812305dcace48fd71
- Reports/plant-touch-20261221/point-flower-brush-rest.png  c0cf262ebeeb593379367f0c58d784818e6dd3dbe096524495ff00275bac7af5
- Reports/plant-touch-20261221/brush-06.png  59528d7a5df319d507fd56da20e1cc9f7a20ad81bf019ee226e20f3754bda1f3
- Reports/plant-touch-20261221/brush-22.png  1719938bfb6db8adf8c704c42e2f40156205dfd32cdcc0a3ec1f2cb5c5f2464b
- Reports/plant-touch-20261221/brush-35.png  e8e10461cf337dc89ddbdc9ef6da442d1fed8356cb973a2c386a4ed9b18d246f
