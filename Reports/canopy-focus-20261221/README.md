# 四季树和打人柳 · 选中后收起识别画面

基于 b292ab9ef7a01ebcb48d8487310acb8005eea8f1。主相机旧图中检测预览挡住树干，左侧状态压住树冠。ParkSharedInterface 现在让已选中且跟踪有效的实体树沿用现有聚焦逻辑。继续识别，收起中央预览，状态显示 tree view active。沿用原有位置判断，树偏左时文字靠右。菜单不移动。失跟时若收到新画面则重新显示预览。

![春风、柳枝、树疤与开箱](comparison.png)
![主相机春树](main-spring.png)

## 检查

沿用上轮 canopy-live-20261221 的原工程、YOLO 服务和 Miti360 静态标定图，分别执行 live.py season 1 和 live.py willow 1，最后执行 verify.py。保留原始运行目录，重跑需改用新编号并同步核验脚本。原始图及 live.jsonl 在 D:/MagicMRSourceCandidate/20261120/.codex-tmp/miti360-hci-模式-canopy-focus-20261221-模式-r1。隔离输入和服务日志在本报告目录下的同名运行子目录。核对 1858 项基线和两个测试增补文件，恢复 1840 项。生产代码仅改共享界面的两行。

四季树 236 条、打人柳 133 条。第 6 帧无目标，预览可见。恢复同一实例后检查预览隐藏、状态右移和菜单未移位，模拟手势和动画断言通过。最低可用内存采样约 3.32 GiB。查看两张拼图和三张主相机截图。主相机旧预览区域亮像素数由 163696 降为 10193 至 14263，只用于确认大面积遮挡消退。柳树下垂叶片靠近菜单，部分正交测试图菜单仍遮树底。黑底为编辑器输出。

本轮未改其他场景、未部署树权重，未验实际头部移动、真实手势、更新后的 Android 包或 PICO 透视。

## SHA256

- Assets/Scripts/Perception/ParkSharedInterface.cs  92cd7c7df047dfa50222fa43748924207ee0965ba3ea8240ad05444ea779f509
- Reports/canopy-focus-20261221/run.ps1  61c229db294d26f6935e5fdadd3637f5781e065c7d4d84e279917ebf09dd6503
- Reports/canopy-focus-20261221/verify.py  2cecc89164d43caff164e21ecc08179de5579d67a3c61b2330e847a5c0cb73cd
- Reports/canopy-focus-20261221/live.py  94bd93fd82eaf222aa65e093a1b761a24c431d22df79793818c8becb230ea753
- Reports/canopy-focus-20261221/winter.cs  d7b2c4d18fbf8028fd8d305521f14858fa32ed536cdb7ebe3d9bbfcca4a177d8
- Reports/canopy-focus-20261221/willow.cs  520d746c1a6213e17856bdca530d2d9aa6c325dcfb2de394dff96a75a877aeea
- Reports/canopy-focus-20261221/TreeLive.cs.txt  5a7f06d404913c4eaf54d2701526dd0beaf094999e8c878e66d93d281dc5dcd5
- Reports/canopy-focus-20261221/evidence.json  bc377b0b874a87aae9c9f03c9ffb1a7b6238d4ba603a5150a0307e741891e0f3
- Reports/canopy-focus-20261221/comparison.png  d929336092f835fcc115dd99c06bde3d7e697a75ca980d17d1f83aafa88c5f0d
- Reports/canopy-focus-20261221/regression.png  8aa73ea80fab821158b12f524bb6b423aa7a5ad154577f69be93d916bb3d0fee
- Reports/canopy-focus-20261221/main-spring.png  dc7597e33639e7e192f471d18d20e57b645ebb4ccd8da96c203ec532a1887fee
- Reports/canopy-focus-20261221/main-dark.png  6eeb14377ee50836add8772ea830ea221ce3681b56803f115f8d84cc64f19e7b
- Reports/canopy-focus-20261221/main-natural.png  52345e5111742756eae5e72bb277fbe71d832e64e4255d94dde75f3104d49f4c
- Reports/canopy-focus-20261221/season1-foliage.txt  d77b4e6de03be9ac13aff5cbded5a149fe38ee4efd58e52e5d5592783a35bfb6
- Reports/canopy-focus-20261221/season1-focus.txt  d8c73ec9cb7be7c5e52cb70b950c827c48c15611a704091a4917eb3b974d0812
- Reports/canopy-focus-20261221/season1-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
- Reports/canopy-focus-20261221/season1-gesture-timing.txt  74780cae0cc532dd2e45fa71f15d6431de3f4b092efb77c5f052d33e5ff841f3
- Reports/canopy-focus-20261221/season1-public-picf-chain.txt  59f537fc2cabcb67202ba8a88e2482f8dcb3601d6483f6c490929769b53faef3
- Reports/canopy-focus-20261221/season1-result.txt  9d968cf1d21ee45109616ad949d036b26921a3273efc348d3b6d7b17462cb5cd
- Reports/canopy-focus-20261221/willow1-focus.txt  d80c92ccf0757f940fac7b66decdf4f44aee575bf13758426a75fcd986b9d5c8
- Reports/canopy-focus-20261221/willow1-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
- Reports/canopy-focus-20261221/willow1-gesture-timing.txt  f59344d2cead2190b0a29b47c685acbbadcfcab79a93d9d1f4d57ab4aa245ef3
- Reports/canopy-focus-20261221/willow1-public-picf-chain.txt  432a4fda2e1c83b51147da71d3982acddd0caac36ea45f021e44bb89da0d440b
- Reports/canopy-focus-20261221/willow1-result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
