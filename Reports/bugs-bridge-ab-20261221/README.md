# BridgeStereoFusion 虫类候选同图回放

2026-12-21 19:35 +08。父提交 21b5e2acb418fbf5f37026c3d0641d87545765ff，Unity 输入 eaf7e7b8 的 android-headhud-20261221 清单 1860 项，只替换 HciBugOutcomeChecks 测试。固定服务源码，手动进入保存的 Bugs 场景，Unity 真实 JPEG 发送、TCP、CPU YOLO 候选、接收器及生产 ProcessHandSample。重复开发照片，右眼横移 40 像素，模拟头手、手动拟合，双目标为拼图。守护脚本的旧文案只描述合成输入，实际服务和帧摘要见 evidence.json。没有验证头显实拍或发布模型。

|运行|回包|定位帧|定位帧采集到回包中位 / P95 ms|第一组拼图|第二组拼图|
|---|---:|---:|---|---|---|
|衣鱼版 silver-r3|220|155|118.3 / 159.8|只追踪蟑螂|可重选|
|增补版 positive-r3|220|173|118.3 / 147.76|可切换|可重选|
|增补版加负例捏合 positive-r4|222|175|118.3 / 159.83|可切换|可重选|

定位包含误报。每张探测图连续六帧，不能视为六张独立样本。增补版在 640964060 正确追踪蟑螂，647738957 识别正确但深度不可靠。衣鱼版前一张无框，后一张误报蜘蛛且框被拒绝。两版均追踪 554187722，对 625863741 与 735968772 未形成追踪。第二组用 554187722 替代原蜘蛛，第一组失败保留。两版均完成单体四招、拒绝重复 D、撤销、失跟重确认、第二组 UI 拦截和重新捏合选中仍在追踪的蟑螂，检查过三份动画总览。

衣鱼版四张衣鱼无框。增补版 398995277 被追踪为蟑螂，710617067 同时出现蜘蛛和蟑螂。无自动选中。r4 与 r3 九个探测用例逐帧类别及四位小数置信度一致。对 398995277 捏合可选中蟑螂。对 710617067 先尝试蟑螂未命中指定对象，再尝试蜘蛛成功。选择没有触发施法。两版均不作为生产权重。下一步核对重叠异类框的选择歧义与历史 ID 复用，保护正常双目标切换。

开始时旧服务目录哈希不同，改为隔离读取父提交。silver-r1 测试日志帧号类型错误，改 long。r2 第一组只检出一个对象，超时日志访问已销毁渲染器，后续移除失效引用，显式记录首组十帧结果。失败摘要、三次回放和资源记录均见 evidence.json。守护和服务最低采样余量合计取最小值 4.086 GiB。隔离工程原 1840 项已核对恢复。原始目录 D:/MagicMRSourceCandidate/20261120/.codex-tmp/hci-bug-outcome-bugs-bridge-ab-20261221-加运行标签，日志 Reports/bug-effect-review-20261120/bugs-bridge-ab-20261221-加标签。根目录本地训练环境执行 verify.py silver-r3 positive-r3 positive-r4 可复核。

## SHA256

- Reports/bugs-bridge-ab-20261221/Replay.cs.txt  be60b08c3a25c85d057fb39978ca7bc847884a37e47d2b97f76c0806bacff146
- Reports/bugs-bridge-ab-20261221/Pinch.cs.txt  93a3545e44959ce1cea924528a0c58f7893a481cf819cedabf10c1395635a39c
- Reports/bugs-bridge-ab-20261221/run.ps1  52d6eec79f91ed1276d557f1f493ae125c3018302df4b33c3da6e72d3a82116e
- Reports/bugs-bridge-ab-20261221/live.py  bb35a475e4ea73a38c6a12ba9e00e0b1b9a41881ef16e866a4d242a6bc219ad7
- Reports/bugs-bridge-ab-20261221/verify.py  9c98b95d0dc499e633a4a0384aa6306d10589fbe224dac356046d88420287d83
- Reports/bugs-bridge-ab-20261221/evidence.json  6c7862159475f581924668d1cbc8bf11ababfdcb7557bc584e786d3d1aef3818
- Reports/bugs-bridge-ab-20261221/silver-r3-frames.csv  b8bca25fff33d0fe62ca70ea9e7016c48aac3518283e42e2be424c55e4fa9fdc
- Reports/bugs-bridge-ab-20261221/positive-r3-frames.csv  0eef7ecc6d39137d8a6e4210b287d4a4b097f9df9a50f7ab3f0df76f79728db2
- Reports/bugs-bridge-ab-20261221/positive-r4-frames.csv  8b5a514ea9afecd15067613db0cd78679d1ede40065ab587d128ee538327954f
- Reports/bugs-bridge-ab-20261221/silver-r3-preview.png  52ffcf56cb1fb419043a5c4e345bd04f7cc8d2ec5dd4370a43e0704a9a4413a2
- Reports/bugs-bridge-ab-20261221/positive-r3-preview.png  dbd6c490604c11602a53198e4ffe4d4defba6297872b217d6c2cb93a9ad016d0
- Reports/bugs-bridge-ab-20261221/positive-r4-preview.png  9d4eafa5007f88e0a13d2f08639e914f98d31ff5bae7f64c85753cf08194c5ce
