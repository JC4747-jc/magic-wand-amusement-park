# 蟑螂与蜘蛛的星轨和金币动画

基于 mr/jc c79ba4f667c26264db820e34ff29341bd5fb2671，使用湖景包的 1858 项输入，覆盖下列两个 C# 文件。保留反馈池和 1.6 秒生命周期。

C 的 24 颗星拆成 8 颗主星和 16 颗尾星。第一轮转身时星面侧转成线，第二轮抵消父级旋转，增加朝向和半径断言。D 的 16 枚金币分层翻滚，8 块碎片低飞淡出。触发后约 1.05 秒，最低金币与最高碎片的局部高度差在蟑螂和蜘蛛上分别为 0.1213 和 0.1283。

在本机隔离检出目录使用 run.ps1 -Checkout <检出目录> -Run -Mode BugReward，再单独运行 BugNatural，最后执行 verify.py 核对原始结果。第二轮合成关节输入分别 156 和 112 个样本，接受 12/14、8/10 个事件，含预期拒绝。详见 checks.json。已查看 comparison.png，逐行是像素旧版、新版、自然旧版、新版，列为蟑螂 C、D 和蜘蛛 C、D。旧帧来自 bugs-current-20261220。仅桌面合成测试与静帧检查，未验证真实识别、新 Android 包或 PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  2d92d7fce580ca3127702075900522eafa3f904d970caf27069cff6d2f32acb4
- Assets/Editor/HciBugOutcomeChecks.cs  f107bf59a84769e3e1cb5e103334d3f59dcffe3f5b2d1f57947da4f540feeebb
- Reports/bug-arcs-20261220/run.ps1  69ce9dcf4684d8838be2f2c584ba9fe251fbf2004a7590eca612e420e965a43b
- Reports/bug-arcs-20261220/verify.py  fdaf6dff95ef901d26ddfce6fbc5c6ed1fda6969a88fc24e372de7e14fcc3bdd
- Reports/bug-arcs-20261220/comparison.png  6d89022e7900f7098544c71db045d1f28caa2e19bfe662e3f1e5608341f70f7a
- Reports/bug-arcs-20261220/reward.png  19d2782379b9ed282e11e16f19c3ff427149a624926d041ea38901d66226e6bb
- Reports/bug-arcs-20261220/natural.png  02fe2a22a4c26892a3bf021fc17420382fe5ebe1a515551866a17aae1c660620
- Reports/bug-arcs-20261220/checks.json  ec68b1716e23a4ed81a619f91877e7ae1edd8a86fd56ab896da01b1a94ed7262
