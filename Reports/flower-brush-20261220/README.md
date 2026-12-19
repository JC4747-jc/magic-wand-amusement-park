# 指尖拨动与连续花形变换

2026-12-20，来源 mr/jc a2c672a18e0a9693df4c1edc09aad016dfcfc87d。指尖附近 0.012 局部单位内连续减小推力，正中心亮起金光，消除穿过中心时向上弹跳。静态花冠测试原有 315 点位移，现为 314 点位移，中心零位移和发光另做断言。

![花形开始向球形聚合，散开中改为方块](brush.gif)

- Unity BridgeStereoFusion → ParkPlant，1864 项输入，原始 1840 项复原。CPU YOLO 重复处理一张公开双目图，共 156 次回包，首次为冷启动。合成头手通过两组四效、局部拨动与失跟清除。最低采样可用内存 4.80 GiB。
- 追加检查直接驱动同一组件，分别在无手和模拟指尖移动时执行相同的 36 步，每步 50 ms。花变球途中散开，随后转向方块。31 帧出现位移，17 帧同时存在拨动、散开和形变。最大额外位移 0.02463 局部单位，停止采样后末三帧 2048 点位置、颜色及大小回到对照。单独的 25 ms 穿心测试最大相邻位移 0.00257。主相机局部截图抽看 12 帧。
- v1、v2 首次主相机截图附近定位过期。v3 避开在途请求后首张截图仍出现约 0.399 秒采样间隔并失跟。v4 在发请求前预热离屏读取后通过，生产超时不变。结尾定步抓图时采样间隔约 0.384 秒。离线帧不能证明实时性能，新增阶段未验真人手势、PICO 或 Android。verify.py 依赖本机 v4 日志、原始帧、旧清单及复原工程。

## SHA256

- Assets/Scripts/MagicMR/PointFlowerMorph.cs  ab067edbdfb4937ab3ad1e80325aaa185a1a267c1d9c1339d0613d5d7d093537
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  d15bba490ccbcf5a38ef3d839b50b536679cfc3ee3f3573250d5b36cff179c9c
- Reports/flower-brush-20261220/verify.py  a0426162512d6f032786f54bf3e8f1fced9aba2eb701d6f83bd4e328470e6ce5
- Reports/flower-brush-20261220/brush.gif  e7232919266a9cf3fe4c26e6a942a710246d55dc3a1dc453f88c3927fc5c0508
- Reports/flower-brush-20261220/trace.txt  d6ea779c251c62bd73df94e59719a5c291e5d02d480536d7c450bc8393780726
- Reports/flower-brush-20261220/checks.json  556a94a0a910148c0f21d5f8fa5d82d2032fcf4b70cc3aa2b69d0f3a3324306e
