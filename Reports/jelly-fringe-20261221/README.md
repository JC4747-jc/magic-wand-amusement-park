# 透视出租屋 · 水母灯伞缘

2026-12-21，父提交 32ada2f5e163cde7fe46f038b451ff45b4102a26。仅修改 NaturalJellyfish.shader。按投影高度为 48 条边缘触手调整宽度，沿伞缘加入两道循环柔光。投影占画面高度 12% 以下使用远景宽度，32% 以上回到模型原宽度，中间平滑过渡。保留原网格、长口腕、透明混合和交互。

![同机位原版与最终版](fringe.gif)

![近景从左至右为原版、固定加宽版、最终版](near.png)

r1 为原版。r2 固定加宽，近看尖刺明显，未采用。r3 为最终版。检查 16 个相位，逐一比较 640 方图主相机同帧带触手和去掉短触手三角形的渲染，任一 RGBA 通道差值超过 20 计入。每帧平均差异像素 62.19 → 253.06，四邻域孤点 16.38 → 4.94，垂直相邻像素对 28.88 → 199.13。每个相位的孤点比例均下降。近景四帧相对原版的 alpha 变化像素均为 0。已看远近关键帧，末梢仍有断点。指标反映整体覆盖，不能证明每根触手连续。动图按脉动相位采样，黑底为透明区，横向漂移周期更长，重播有位置跳变。

三次从 BridgeStereoFusion 进入 ParkRoom，147 份录制文件、TCP 回放、合成头姿和手势。每次 B 28 帧、C 20 帧，四效果、过期、恢复和手势中断通过，角落透明。只替换测试用采集脚本，三轮 1864 输入间仅着色器改变，1840 项还原，最低采样可用内存 3.93 GiB。未测现场 YOLO、Android 或 PICO，上一 APK 不含此修改。

本机 run.ps1 依次使用 r1、r2、r3 标签和相应着色器。verify.py 需本机独立工程原始帧、日志和上一轮 Android 输入清单。evidence.json 各帧 counts 依次为差异像素、孤点、垂直相邻对、有 alpha 的差异像素。

## SHA256

- Assets/MagicMR/NaturalJellyfish.shader  8b5dbda626719ae9cd0d5e617e1656419bc277fc0daaf374a9704a3feffe3ecc
- Reports/jelly-fringe-20261221/evidence.json  437e7a515b3af0ea1eee303b442a38bd458a3520c3a335e4818f54dbd32faf2e
- Reports/jelly-fringe-20261221/capture.cs.txt  c0fc1d124367c9496715d0d0bd0f2b7878541f8227c840072fa24344e0804851
- Reports/jelly-fringe-20261221/run.ps1  458d5caf7d86ef028132b9c22467e243604511dc5ead4622606176a0a0aa0581
- Reports/jelly-fringe-20261221/verify.py  eb650255b14e915f3ace7394a69feb3ea4b038f4f1432db4007213cb80897b7b
- Reports/jelly-fringe-20261221/r2.shader.txt  4e45f95723dc8c7c0d823434de9ee63a9d2c8e0fb4a96ebce32795c408ff86ca
- Reports/jelly-fringe-20261221/trace.txt  970c380caacf9c74cf399011ba08622fafb22883570e015cb413f1593ecce798
- Reports/jelly-fringe-20261221/result.txt  dc9900dea3b6ba535582b9640c6de02b96e6b1867b971d7a497cbbe0f33b35a2
- Reports/jelly-fringe-20261221/near.png  0de464f5731f731968d5cd04ff233cf7bf927a7aae4a143cdb9f6e4c641f8f9d
- Reports/jelly-fringe-20261221/fringe.gif  535922f1a3a4ad435e4fb77aee357b4ffbd086a36f556755338695a6ef85feb9
- Reports/jelly-fringe-20261221/fringe-0-0.png  8ad6608abf4a9a025ad49cd3dfae586c93d92043a114b1246d4cbf8364613ce1
- Reports/jelly-fringe-20261221/fringe-0-1.png  a51c94687d51931d4f6e35a2fbb1f624a7d3d96f4d4055ae384f176fc9f1563a
- Reports/jelly-fringe-20261221/lamp-1.png  ef0d16b3628435cd6257d18d456de999d97514f197cd86dd8a5e0007678ab5e1
- Reports/jelly-fringe-20261221/phase-0.png  734df28c05efa62f17be99fd68744335a8660d70a6cd40cf984f30862ff0f38a
- Reports/jelly-fringe-20261221/phase-4.png  384c9c524a46756fa0fc2d89e4e0a68877c7fe36fb0da98ef163404f00272c28
- Reports/jelly-fringe-20261221/phase-8.png  dd2a38f449939b58258f421571275d778bba04fd34719bfff8b56843047f567f
- Reports/jelly-fringe-20261221/phase-12.png  f959cf65a851fc03161cc5cb5414a5844cd6e271bc5024ba2b8bcedb826bbde2
