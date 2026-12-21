# Android 测试包 2b9216bb

源码 mr/jc 302e1e33f8141c9e3f656966bac28a99f4a50268，基线 70226728。唯一生产变更是[重复编号定位修复](../instance-frame-70226728/README.md)。本机 PICO-2b9216bb-kit.zip，SHA256 fdb7fba68b1cefcb7c95b4edce61e70534b9a24811f43a43af41bc439b194615。APK SHA256 2b9216bbe98e4ad03e39361f4247c5a00b37599550e9651d7dbda171a6682734。Git 不含 APK、ZIP。

[测试步骤](START.txt) · [安装](PICO.txt) · [离线记录](PICO-2b9216bb.html) · [文件摘要](kit.json)

- [生产入口回放](bridge.json) 从 BridgeStereoFusion 确认房间后进入 ParkRoom，保留 TCP 与 PICF，合成双目、姿态和手势。四项效果、过期恢复与手部中断通过。已查看[湖景展开帧](lake-wall.png)，可见极光、雪山和粒子边缘。其余截图未逐张验收，真实透视仍需头显确认。
- [预检](preflight.json) 比对 Git 1860 项，六项检查通过，恢复隔离工程 1840 项。r9 准备类型数据库，r18 生成原生库，r17 仅在两个编辑器入口复用相同输入预检。首次回放路径分隔符已统一。内存不足待恢复后再启动，封包脚本已核对并更新本次原生构建依赖图与库哈希。
- [验包](acceptance.json) 含 15 个场景，首场景为 BridgeStereoFusion。签名、CRC、对齐、40 项必需资源通过。[ARM64 检查](native.json) 比对原生代码段，84 个方法中只有接收方法变化，元数据字符串集合新增 AMBIGUOUS_INSTANCE_ID。原机保留构建记录，运行 verify.py android-instance-20261222-r17 复查。
- kit.py 生成离线包并核对四项文件。旧版参考画面沿用，模拟导出及拒绝旧包回执通过。真实 YOLO、PICO 和盲审仍待验证。
