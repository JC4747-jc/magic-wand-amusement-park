# 双目采集和回复时序

源 mr/jc 68c8a33c52e5159d76e1fae546d87be094e66b5e，2026-12-21。BridgeStereoFusion 中有 PicoStereoCapture 和 PicoYoloFrameSender，未直接挂 ParkStereoReceiver。核实 ParkContentBuilder 基于该入口生成的 Tree、Bugs、Statue、Room、Plant、Pet 六场景均启用采集、发送与 Park 接收器，指向同一链路且 simulation 为 0。此次只改这六场景共用的 Park 接收器。

## 生产修改

- 在纹理上传和 JPEG 编码前记录接收时刻，减去曝光到接收的时间作为帧龄起点。原先会漏计同步发送耗时。保持 300 ms 空间和 1500 ms 识别上限。
- AcceptPair 成功后同时保存帧号和发送端写入 PICF 的毫秒时间戳。检查 PC tcp_server.py 原样回传该值。仅比较相等性，不与单调曝光时钟相减。同帧号错时间戳不消费等待槽。真实路径唯一设置等待的位置同时绑定时间戳。跳过 AcceptPair、通过反射直接注入帧号的测试夹具没有该绑定，不能用于证明发送时序。
- 未改变 5 ms 眼间窗口、深度阈值和场景手势。采集端复制 SDK 图像，每次灰度转换创建新数组。未证明头显驱动的时间戳精度，也未解决左右图内容错误但时间戳合法的情况。

## 验证

在根目录用 Tools/compile_magicmr_managed_bounded.ps1 依次运行 -Target MagicMR 和 Application，均指定 -RunId frame-binding-20261221 -RuntimeRunId frame-binding-20261221。然后运行本目录 verify.py。Editor 配置下 78 和 59 文件编译通过。脚本比较父提交与修改后的 C# 片段，提取真实 PairWindow、SelectPair、采样插值、时序、追踪与回复门控，模拟时钟、发送耗时、设备和控制器。检查场景序列化引用及哈希。首次探针签名不兼容事件委托，补齐单参数重载后通过。

- 5 ms 边界、超限 1 ns、重复、右图缺失、延迟到达、游标单调、缓存恢复与旧帧拒绝均通过。
- 发送时间戳为零、前一毫秒或后一毫秒的同号回复，原版均消费等待，新版均拒绝，随后正确回复仅放行一次。连续追踪、三种失追、暂停、禁用与跨段恢复均通过。
- 模拟已有 10 ms 帧龄，再耗时 10、350、1550 ms。原版三者均进入空间处理。新版分别为允许空间、只识别、全部拒绝。

仅为托管编译与确定性回归。未运行实际 TCP、Unity 场景、Android 构建或 PICO。旧 APK 不含本次修改。

## SHA256

- Assets/Scripts/Perception/ParkStereoReceiver.cs  1e339bbdd49bdcb728c07b59f699cff4cbbb2bc53fdfc10c8596cc214ac5ee91
- Reports/frame-binding-20261221/verify.py  e71be4f5613808d94dd6ab944c9bc8039859acc08a457fc2a62d5df22510a4a8
- Reports/frame-binding-20261221/evidence.json  6068b7d80c51009b87075c99bc5beeb5dd4374e818942cb4d8bf0759922cbbd1
