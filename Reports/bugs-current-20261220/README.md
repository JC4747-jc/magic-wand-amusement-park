# ParkBugs 两种昆虫 · 当前包源码动画回归

2026-12-20 02:30 +08，来源 mr/jc af82ac3f14426141bf3e11944a043da6e4101191。[七个分支头和差异](inventory.json) 相对固定 8359a0cb，限 Assets、Packages、ProjectSettings、object-detection-demo，按路径统计，重命名计删增。远端同名快照现指向 8e6c1cf4，基线未变。计划 14 场景均与 android-lake-20261220 对应 Git 场景字节一致，额外为 ForestBlockout。此为目录和包清点，未完成全分支语义审查或 32 效果总验收。inventory.py 重新查询当时远端，隔离目录运行可避免改写本次记录。

以对应 1858 个 Git 输入在独立工程逐次运行 run.ps1，参数 -Run -Checkout 指定 checkoutBase 检出，-Mode 依次为 BugDance、BugPixel、BugReward、BugNatural。bounded.ps1 源自上述提交的 Tools/run_room_magic_review_bounded.ps1，增加三种既有测试入口和相对路径适配。verify.py 依赖本机输出与阶段日志，核对输入、结果、关节记录和 1840 项原始文件还原。四次采样可用内存最低 5.65 GiB。

- [像素切换](pixel.png) 单独的合成动作派发覆盖首 A 换网格、B 蒙皮腿部动作、再切回和撤销复位。蟑螂和蜘蛛为 8872、11976 顶点。
- [卡顿舞](dance.png) 两种外观共 280 个关节样本，8 次 B 各接受一次，包含完整和中断测试。检查分段停顿、关节、锚点、忙时拒绝撤销和复位。
- [像素眩晕和奖励](reward.png) 与 [自然外观](natural.png) 共 268 个合成关节样本，24 个动作事件接受 20 个。像素组先触发 A。两种昆虫 C 转约 720°，D 各 16 枚金币和 8 个碎片，重复奖励拦截、撤销、失跟中断和重获检查通过。
- 已查看 36 张帧的四组拼图。当前奖励帧中碎片和金币挤在同一环，蜘蛛眩晕星点密集，后续需调整并复看。样本来自保存的 ParkBugs 场景，未验证真实 YOLO 选中、实体手势、双眼、真机性能或最终美术。

## SHA256

- Reports/bugs-current-20261220/inventory.py  32432485fd21082cd8857a68c27e195e73c121a4861c034a7edd4e8a3cdbeb3b
- Reports/bugs-current-20261220/inventory.json  f07358c207b8d39aa2c346f00ae91c4709def6e308108eec623157ba6632a9ff
- Reports/bugs-current-20261220/run.ps1  9151bf9cbc5539fa5be680b2cd5d881aaa7e3cb19a125c61de47db924640c731
- Reports/bugs-current-20261220/bounded.ps1  458dc09e3bf78af993356f44fe70ca659d906218a666752b7d006579ac5bf758
- Reports/bugs-current-20261220/verify.py  094bc5ee2bfead15a130ad4534b60700cb87034db807f299d2d0d86f3637737d
- Reports/bugs-current-20261220/pixel.png  0bcde4cf3b762dff0542292f5bf2f31d5a99563ade9284cffcc6e702e48cabce
- Reports/bugs-current-20261220/dance.png  4fbe3559d04b46c3f71d6b9607b03dcfbab777df2573dae69501e2120894af82
- Reports/bugs-current-20261220/reward.png  1e455af36735f06651107a3bdce92af4300395b8859bf9e66c633c3776caf5f7
- Reports/bugs-current-20261220/natural.png  648933868b70cb4b0a3007c19e4fde31523c7e3a44c66c161f379fc7f61138e3
- Reports/bugs-current-20261220/checks.json  309aac456cd36ef25e9e3c742b4a708758295ceb3cae0774e3cfafcb09662697
