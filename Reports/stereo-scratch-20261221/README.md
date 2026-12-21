# 双目匹配临时内存复用

对照版本 mr/jc 07e99b67。将 traeye 8e6c1cf4 的分线程临时区、差值绝对值和列和复用移植至 Matcher.cs.txt，补上双向滑动、输入异常清空和原地内点筛选。保留 JC 九点取样、Room 反查、树木双眼支持、标定与置信度判据。76883e23 新增自适应取样和跨帧深度约束，依赖目标历史，未启用。b572879f 添加动物生成器和着色器，未接入。

运行 test.ps1 时传入新的 -Tag joint-c 等空目录名。对照 Baseline.cs.txt 仅改类名。joint-b/replay.log 记录 138 组双向、低纹理、边界与随机位置测试，另有 12 对双目图的 18 个区域各测普通和左右反查两次，共 174 组逐字段检查，包含每个取样点及树木支持判定。还检查空图和四种不合法焦距清空旧点。fixtures.txt 中 center 为中心探针，其余为已存 reply-1 的目标框。未重跑模型。两线程先后运行。

同一 Miti360 树框预热后连续 40 次，正向托管分配从 402240 降至 0 字节，反查从 721920 降至 0 字节。使用预分配的外部数组，首次线程缓存分配未计入。Mono 单次测量不能推算 PICO 帧率。出租屋已存座椅框双向结果均为 2.61555 米。部分植物、树木框仍然无有效深度。

compile.ps1 -Target Application 分别指定 -Profile Editor 和 Android。使用原有 room-reach-managed-20261221 引用，候选独立存放。evidence.json 保存脚本、输入索引、编译产物与来源哈希。

## 2026-12-22 近点版回放

bridge-aim.ps1 按 mr/jc cce99cbf 的 Android 输入清单加载 1860 项，仅将 StereoPatchMatcher.cs 替换为 Matcher.cs.txt，另加六项编辑器测试文件。bridge-inputs.json 中旧编译记录只校验历史对照，实际输入以 v2 的 source-input.json 及启动器逐文件记录为准。

Unity 保存场景从 Confirm room 到 Room，原 TCP 接收回放的 PICF 识别结果。四项效果、目标过期、重选和手部中断均通过。回放末尾手部断流 0.2084 秒时目标仍在跟踪，水母已清除。237 张图均记录摘要，人工查看 recognized-room-effects、swan-lake-wall 和 lamp-2。雪山湖边缘粒子、半透明水母和糖果可见，黑底无法验证头显透视。最低采样可用内存 4.188 GiB，磁盘增长采样最大 24 MiB，1840 项基线文件已恢复。

compile-aim.ps1 对 Android 的 MagicMR 和 Application 分别编译 80 和 60 个源文件。aim-replay.json 保存证据索引。此轮仅做编辑器与托管检查，未做实时推理和头显验证。

## 2026-12-22 植物和树木

基于同一 cce99cbf 源和 fdefb87b 匹配器，生产范围仅替换 StereoPatchMatcher.cs。分别运行 plant-aim.ps1、season-swipe-aim.ps1、willow-swipe-aim.ps1，MAGICMR_TAG 为 2、4、4，复用 bridge-aim.ps1 的 Checkout。三次结束后核对全部 1840 个基线文件。plant-tree-index.json 记录成功与失败证据。三个回放均使用已保存的 PICF 回复和模拟手势，回复次数包含重复图像。

|场景|回复|验证|看图记录|
|---|---:|---|---|
|植物|109|选中同一实例，四项手势，2048 花点，停止回复后过期|笔刷触碰时青色亮点，离开后恢复粉色|
|四季树|139|唤醒、季节、阵风、撤销与重置，4 次横挥速度 1.072 至 1.081 米每秒|秋季阵风与树脸，菜单遮到树根，叶片局部遮到眉间|
|打人柳|94|挥枝、树疤、宝箱、撤销与重置，横挥速度 1.074 米每秒|挥枝时暗色树干对比低，宝箱近景能看见七枚金币|

四季 v2 旧测试断言五个渲染器，v3 按当前树脸逐项验 11 个部件及九点笑脸并扩大特写。v4 result.txt 仍保留旧版五个渲染器的文字，实际以 seed-face.txt 和 season-swipe.cs.txt 的断言为准。v3 第六个样本基础规则触发而乐园未触发，缺瞬时速度，无法判定原因。v4 按 canopy-swipe-20261221 的正例将模拟步长从 3 改为 4.5 厘米，同时记录实际时间、位移和两种识别结果。未修改生产阈值。不能从快速正例推断慢速边界一致。

尚未接头显或重跑检测模型。

## 2026-12-22 石像与匹配器接入

本次基于 mr/jc cce99cbf1d9e8ecc189f9ccae22393b768cbe925，仅将验证过的匹配器用于生产代码。原文件 SHA-256 为 520c67bb4b1d4a3e5816dea59ae0df35039b72c8d7c7787c15ef868dac53033f，新文件为 fdefb87b0a1317f847ba8ea7b62803ea686e67b5d706565baac55fd6872f459a。保留原 meta。文件与回放摘要见 integration.json。运行脚本及原始截图保留在本机构建目录。

depth-replay.json 对应四对 ETH3D 标定图，每对三条回复。深度跟踪日志与旧版哈希一致。两对选中距离为 1.9939 和 1.9388 米，其余为低置信度和无目标。仅验证平移，未证明真实尺度与方向。测试专用脚本使用隔离临时 meta。

hci-replay.json 对应原始 BridgeStereoFusion 入口和 TCP 回放。A/B/C/D 首次触发在第 5、21、57、67 帧。113 帧短丢失清掉故事、花园和放置面，132 帧长丢失清掉旧目标。新目标 154 帧再次打开故事，163 帧再次抬手后复位。检查 13 张截图中的故事全景、两张卷轴特写和花园，首章与重选后首章可读。菜单仍在测试截图上方。B-stretch 和 rise-1 同帧，不能计作两个独立姿态。

ParkStereoReceiver 使用常规、反查和树木支持路径。StereoFrameDiagnostics 保存结果类型，StereoYoloLocator 也调用共享匹配器。未改火机专用代码，未验证其场景。0b8dfaa4 测试包早于此次接入。Android 原生、实时 YOLO 与头显仍须另验。
