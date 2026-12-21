# 小树 · Unity PICF 点选与前景偏离

源 mr/jc 5f9eacc3024debafc290e6543e3b3adde0533ea4，2026-12-21。复用[离线诊断](../tree-miti-scale-20261221/README.md)刻意挑选的 4 对 [DeKUT DSAIL Miti360](https://huggingface.co/datasets/DeKUT-DSAIL/miti360) 已见图，CC BY 4.0。[校正和缩放](../public-tree-miti360-pilot-20261122/README.md)后用 Unity 编码和回放。不是独立精度评估。

从 BridgeStereoFusion 点击 Tree 路由到 ParkTree，保留保存的发送器、PICF、TCP、CPU SceneRouter、候选权重和接收器。关闭自动采集，注入左右灰度、标定与固定姿态，手动派发真实回包。每组清除 Unity 场景目标并同步重发同一左图五次，末次向唯一已跟踪对象发送模拟捏合。服务端跨组保留时序 ID。无连续走动、真实手势、设备、完整动画或跨图身份验证。

|样本|[640](picf-640.json) 点选|[960](picf-960.json) 点选|960 与作者框 IoU|
|---|---|---|---|
|试验 2 圆柏|无框|1.6454 米|0.805|
|试验 3 草丛橄榄树|无框|1.9026 米|0.611|
|试验 5 偏框|无框|0.9942 米|0.166|
|确认 2 距离边界|2.9846 米|2.9887 米|0.721|

两次共 40 个测量回包，不含预热。各组五次检测相同，凡跟踪成功均从第三次开始，第五次点选。960 在试验 5 的中心 x=479，已偏出标注横向范围 208–406，但仍被点选。其他树未完全标注，不能认定为背景误报。当前生产树权重保持空。下一步优先验证偏框是否能用局部深度和相邻帧证据排除，同时保留试验 3 命中。确认 2 距 3 米门槛仅约一厘米，不能说明实际移动中稳定。

表中为 Unity 轴向估计，不是测距真值。记录从发起编码到处理回包及当次点选结束，CPU 中位数 42.76 / 84.98 ms，仅固定样本同步测量。两次输入摘要一致。每次核对临时工程 1860 项及恢复后 1840 项。最低可用内存采样分别 4.251 / 3.494 GiB。

r1 测试精简时缺共用 HciSeasonTreeHandPump，恢复后 r2 使用 live-r2.py.txt 运行 960，r3 使用 live.py 运行 640。verify.py 参数 2、3 分别复核本机两次运行，依赖原始日志、固定图和模型。仅上传脚本与检测证据。

## SHA256

- Reports/tree-picf-scale-20261221/live.py  90d40c5fb5931d99516d0fae1ac6abafab1c254f384861702befd37c8a35542a
- Reports/tree-picf-scale-20261221/live-r2.py.txt  44cc8cb963b8af565a09b00046ef790f35703834955786fb9fef4c4db0218655
- Reports/tree-picf-scale-20261221/run.ps1  7c144ceddb6f8bb6449d7a594c825ccaa855dcaafac6c7180a9b895deb509129
- Reports/tree-picf-scale-20261221/TreeLive.cs.txt  13db0c13aa959ccdee3a0a318da5003d4fc1970fd275d4c5a70b87f00c540237
- Reports/tree-picf-scale-20261221/willow.cs.txt  5811c88cc2811d319555297c7cb39b0905c36328da93ebede06021aec810c1a5
- Reports/tree-picf-scale-20261221/verify.py  f61ccad4575ec7df1905e17fb72f88c3dd8c739236065ed555fa3a9087f7a0d2
- Reports/tree-picf-scale-20261221/picf-960.json  5a2721f6cb79da4920330332a3058c2e73aa2746d0a4c0e7afb2706eec8563c6
- Reports/tree-picf-scale-20261221/picf-640.json  46113d51e2706118564daf40010d2b44649f16142edaba44fabfa1455ad68b7a
