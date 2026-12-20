# 四季树与打人柳 · 远景改动后联测

2026-12-21。发布父提交 9e8ee845dccdc46c8f3852e2b282da072be4b8c2，构建及服务来源 6507c7832a586fa926d9bccbd65e4bf6dd10c46f。沿用 android-distance-20261221 的 1858 个构建输入，隔离测试替换一个编辑器检查文件并加入测试适配器和 meta。验证后核对原 1840 项全部还原。生产代码、阈值、权重和 APK 未改。

![实测秋叶](autumn.gif)

编辑器正交检查相机，28 帧，采样跨度 2.32 秒，按时间戳量化到 10 毫秒，末帧停 200 毫秒。核对 672 条位置，平均离地高度从 43.8 cm 降至 0.48 cm。已看 GIF 解码第 2、14、25 帧和下方两张拼图。仍可见青色定位标记，冬树、柳树的部分正交视角菜单遮挡树底。

![春季花瓣与打人柳](comparison.png)
![夏秋冬与柳树](regression.png)

## 识别与动作

通过 BridgeStereoFusion 菜单打开 ParkTree，保留原发送、接收、双目和点捏选择。CPU YOLO 使用隔离 OIV7 研究权重与 [Miti360 公开双目图](../public-tree-miti360-pilot-20261122/README.md)。重复输入 000002，前景 IoU 约 0.923，轴向距离约 1.66 m。第 6 帧切入 000003 得到空回包，实际是漏检树木，见[五模型诊断](../tree-miti-distance-20261221/README.md)。切回后连续三帧恢复。模拟手、位姿和 0.6 m 拟合。没有现场相机、真手、头显、泛化或生产部署结论。

- 四季 r6 235 次回包，最大相邻时间戳间隔 333 ms。换季四次，夏季 24 叶移动，冬季零活动叶，春季 16 花瓣和 8 叶。打人柳 r1 127 次回包，最大间隔 507 ms，覆盖暗色、挥枝恢复、树疤、封印开箱和撤销。
- 两轮 A/B/C/D 经 ProcessHandSample，保留与旧无参识别器逐样本对照。HCI eae26868 的 C 使用右掌瞬时速度 0.85 m/s、XZ 比例 0.65。单向模拟横挥触发速度 1.038–1.082 m/s，5 次各一次。未覆盖所有方向、速度边界与冷却冲突。
- r1 菜单抓图附近 725 ms 间隔后失跟，r2/r4 服务启动前余量不足，r3 预热与初始定位同帧后点选失败，r5 旧轨迹两种识别器结果不一致，未记录实际速度，不能认定原因。改为单独帧预热菜单，横挥由每步 3 cm 六步改为 4.5 cm 五步并记录真实间隔。旧轨迹差异保留为待复查。
- 启动拆成编辑器单独启动与服务启动两个阶段。前者连续三次至少 6 GiB，后者仅对本次批处理编辑器释放工作集后连续三次至少 5 GiB。服务期间 3.2 GiB、编辑器 3 GiB 保护有效，两轮最低可用内存采样分别为 3.603、4.004 GiB。测试文件和证据依赖本地原始回包、截图与已有隔离输入。

## SHA256

- Reports/canopy-distance-20261221/autumn.gif  49e628256d690f6c4e78e700d0edbcab86c137ae708aa6e4b1fbfb6156a587a6
- Reports/canopy-distance-20261221/comparison.png  58e25ce75616549bed572208477572a2000b510c3f8090ecb64079ce6fb5533e
- Reports/canopy-distance-20261221/evidence.json  e71afc46e68a696fc740221dc9e68b1dac801ae9444a8342eed89a4bae872570
- Reports/canopy-distance-20261221/fall.txt  aa0bfb7ec741d655bea872fd9916a72bb6e85800ade1e8b372e762b9ec2fbf1b
- Reports/canopy-distance-20261221/first.json  271e1ca04cf4d0b6d9487387daa38287a5538b602707f02ea50d3e827faa352c
- Reports/canopy-distance-20261221/gust-motion.txt  a5c0c4286215f9ab0e64f2951b9d77a087be20b1a17dccd941854309e31b1b27
- Reports/canopy-distance-20261221/live.py  0aea83f0186587f9a3e5e313245544d533c3c67f18ac724c72848a98968f78f0
- Reports/canopy-distance-20261221/orbit.txt  be5306e70da5e0387f50d6184addc5f92c18b1313575ebbdad8d0e531914d9a9
- Reports/canopy-distance-20261221/regression.png  d075b934189360dacce1ee351430a323e16211a09745ae6953654b2380a7a44d
- Reports/canopy-distance-20261221/run.ps1  d4e018274bbe17310329ee4aba3522c597efcbd67a2aefdf192dc98f5719c4dd
- Reports/canopy-distance-20261221/season6-foliage.txt  d77b4e6de03be9ac13aff5cbded5a149fe38ee4efd58e52e5d5592783a35bfb6
- Reports/canopy-distance-20261221/TreeLive.cs.txt  5a7f06d404913c4eaf54d2701526dd0beaf094999e8c878e66d93d281dc5dcd5
- Reports/canopy-distance-20261221/verify.py  cc02c3a2d3fb40c7e9342bf6081038dc0bca45cdd5541134b43ed9a1afccd6ea
- Reports/canopy-distance-20261221/willow.cs  c0b8f3e550fc4af5ba5f7ad6d7c6dfb3aca537251aa58740de346d28f13e3cb3
- Reports/canopy-distance-20261221/winter.cs  e115707d88a01d40f1893932580c150b06dab3ef06643243fe140b938a5f8a69
- Reports/canopy-distance-20261221/winter-gust.txt  2a6519d92d64d0312179c19fc127fb78740d4e2fecc45f37d56dfbfd745ea405
- Reports/canopy-distance-20261221/season6-focus.txt  d8c73ec9cb7be7c5e52cb70b950c827c48c15611a704091a4917eb3b974d0812
- Reports/canopy-distance-20261221/season6-gesture-timing.txt  81b9035cfe074364b2f685890c253439ca078b0843434b637c3fa8981632bda3
- Reports/canopy-distance-20261221/season6-public-picf-chain.txt  c29992b958297800b82d64a74021a65090b20faa36b04a4efec420efaef04fa3
- Reports/canopy-distance-20261221/season6-result.txt  9d968cf1d21ee45109616ad949d036b26921a3273efc348d3b6d7b17462cb5cd
- Reports/canopy-distance-20261221/season6-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
- Reports/canopy-distance-20261221/season6-swipe.tsv  26c2813872a2e3e96dc95166278ddea66f2b12848bf775897171b97943550b56
- Reports/canopy-distance-20261221/willow1-focus.txt  d80c92ccf0757f940fac7b66decdf4f44aee575bf13758426a75fcd986b9d5c8
- Reports/canopy-distance-20261221/willow1-gesture-timing.txt  9c90e81d511f84e9b13821e4838c256149e8aef7f52c963efdd05a2b65fea16d
- Reports/canopy-distance-20261221/willow1-public-picf-chain.txt  06ed492f3a367b54669db0f02adafaa42f1297704e1d73a9b311879696de8717
- Reports/canopy-distance-20261221/willow1-result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/canopy-distance-20261221/willow1-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
- Reports/canopy-distance-20261221/willow1-swipe.tsv  fc07e003f40dfa4c35f42e6bedb8d2ee189d99efec83fc810fbdda834066c721
