# 六套场景的 Unity 封包与采集端对接

2026-12-19 19:45 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 52ad42cc3bacfd398e9ca0a4e80c275ee65f629a。未改 Unity 场景、生产识别代码、权重或设备设置。

## 对应版本

核对 [Android 验证包](../android-flow-20261218/README.md) 的本地文件 Reports/android-flow-20261218/android-flow-20261218-v6/AllScenesValidation.apk，SHA256 f4f94d7e9ba902dbd05a07cc05a3ce3544048980adfa32527d2eb41bb4eb3a0b。来源 c27a37f5e94c988db87659b35b17f27c4bb77107。仅对该包成立。场景入口为 BridgeStereoFusion，先手动选择任务，Room 先按 Confirm room。采集时关闭模拟、回放与 Auto。

sender.json 中 20 项逐一匹配构建输入清单与各自 Git 版本。父提交与本机相同。19 项与包来源一致，ParkSharedInterface.cs 有显示逻辑等变化。分别对两版执行保存场景、菜单跳转、Room 确认、发帧器与 TCP 绑定检查。沿用 [USB 映射](../picf-usb-20261218/README.md)，头显 127.0.0.1 的 5005 临时反向至电脑 15055，采集期间不与生产推理共用连接。场景编号依次为 tree 1、bugs 2、statue 3、room 4、plant 5、pet 6。

## 验证方式

在本机仓库根目录执行 python -B Tools/verify_picf_sender.py。环境为 .NET SDK 11.0.100、引用包 11.0.0、Python 和 Pillow。脚本从包来源提取 ParkScenario、场景编号表达式、PicoYoloFrameSender 封包与小端写入代码，编译时引用原 RecognitionReplyPolicy。临时测试客户端经本机随机端口发 640×480 合成 JPEG。替代相机、Unity 网络组件和 JsonUtility，使用测试时钟与 .NET 套接字。并未运行 APK 或 Unity。

每轮 12 个 PICF v2 包，6 帧原字节保存，6 帧重复拒收。核对回包场景、帧号、时间戳、尺寸、空检测与 CAPTURE_ONLY。识别时效函数在模拟 0.1 秒接受、2 秒拒绝，限制为 1.5 秒。静态检查确认场景接收器对合规帧先清除 waiting，再对非 OK 清除物理目标。复跑结果与首次快照一致。临时合成图未入库。

ADB 无设备，未安装或启动头显应用。相机权限、真实画面方向、断线重连、实际帧龄与 USB 清理待验。采集端不推理，另需生产 YOLO、定位及手势验证。

## SHA256

- Tools/verify_picf_sender.py  80837ec58e9737ce19586886b0790b17a13c2e6e65b97ce652a152a04570ce5b
- Reports/picf-sender-20261219/sender.json  ac6746ca76ad568a6dfd127d8dbec20d12182eebe895b3a87985241900692891
