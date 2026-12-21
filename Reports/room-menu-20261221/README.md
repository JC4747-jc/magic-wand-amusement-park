# 出租屋宽屏菜单避让

2026-12-21，来源 mr/jc 4ced67fc1ea868822d5f2d1929198a5700622713。与[前次横移](../room-swan-motion-20261221/README.md)相比，1862 项回放输入只变更 ParkSharedInterface 和编辑器回放脚本。仅在出租屋根据相机视野外移菜单与状态栏，保留原按钮尺寸。更新在输入检测前和主相机渲染前执行。手部占用、鼠标占用或悬停时锁定布局。

![上图为原布局，下图为调整后，湖景左移并缩小，观察位置向右 15 厘米](menu.png)

人工查看上述前后对照及[12 格横移画面](comparison.png)。原亮点绝对计数误把白色按钮文字算作天鹅，故增加相同视角开关湖景差分。远处天鹅所在 35×27 区域，开关湖景时变化超过 40 色阶的像素由 129 增至 945。该指标只说明区域可见性。

Unity BridgeRoutes v1 虚拟触发 28 项通过，三种布局 4536 条糖果记录通过，1840 项还原。menu.tsv 记录画幅、面板横坐标、最小边距比例及可交互按钮数。方形、4∶3、16∶9 三种投影面板均在画内，每种投影 20 个按钮中心射线均唯一命中。模拟右手已占用时改画幅，菜单未移动。采样最低可用内存 4.34 GiB。未验证真实手势、鼠标拖动、现场 YOLO、Android、PICO 双眼及所有摆放情况。打火机暂停。

## SHA256

- Assets/Scripts/Perception/ParkSharedInterface.cs  0c0c41bd3731bbb7fe2d0b6963e6370122fd011f72983de32ff4868f9fb933fc
- Reports/room-menu-20261221/casts.tsv  d81e5215e64748f05da272cdebe52fbf84a1fb3c8e540167d7546fa0a3373ec2
- Reports/room-menu-20261221/comparison.png  8da8ecc90134ed2befdb9a75a6dcfe6ca6da6190cb03a8ca380f392e9cb9e7c7
- Reports/room-menu-20261221/continuity.tsv  3988cb553dea7ba397d3ba8d296064d01e59f795d1f177c4022b8fe5313c1294
- Reports/room-menu-20261221/evidence.json  48d59f4e3ff097da530c3513ebbe88b9a11104c3e8cceb2a018dc017eb770ee7
- Reports/room-menu-20261221/menu.png  3f7713080b548a750496b8a0d35aa3e077ffa3d9121b1e9dee8f82f8ab820663
- Reports/room-menu-20261221/menu.tsv  662ad99c8e7fe5c7c4fe65cece72259dacaf09ede195c516bb3783bf7e764a71
- Reports/room-menu-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/room-menu-20261221/room.png  c1ee0d679e31240427ad03d3f444dda074a947452e4495009bb7ce4533b1b3d8
- Reports/room-menu-20261221/routes.cs.txt  f65e30d91f8a0aa0d7a4422d0386ddd47a120542429cdc6c7329677a5ca148c1
- Reports/room-menu-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/room-menu-20261221/routes.txt  d624384e5c68a061f4827d203f18f3c72f5b38f895f63eec9a62640468623c78
- Reports/room-menu-20261221/run.ps1  95df02a4b5d0b9cc51f1408b794f8007e5e086e3472bad85516e5c9d2fffd4c1
- Reports/room-menu-20261221/samples.tsv  78a2c7cbdf19f7831133da46fe52d8fd66643c78017e906378cfd2e6af6378eb
- Reports/room-menu-20261221/states.tsv  0d612f418b792d30bb5f5d37e0dfb7774075fc12b8c54fdc00b3984b13269a13
- Reports/room-menu-20261221/sweep.tsv  db5f70f33d11e0c60d6b065d1823a1b51c13b8881169f0f9d8292ed380cc362a
- Reports/room-menu-20261221/verify.py  3fe0d5e51c81b1621658e375f33c1652e2bb0d0bf0971d0715c531480bd9eb0b
