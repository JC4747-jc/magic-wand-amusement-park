# 四季树 · 春风花瓣

父提交 15a49bdc306250f17089f6730fd83197da760150。依据 pico-hci-yolo-vfx@eae26868 的 HciMeetingScenario，四季树 D 为风吹落叶。过去花瓣条件要求 magicTree，四季树无法触发。现在春风里保留 8 片嫩叶，16 片粉色花瓣先被风托起，再向下风侧飘远。32 槽池及手势保持原样。

![上旧下新，初段、中段和后段的透视回放](comparison.png)

已看两张拼图。早期树冠遮住部分花瓣，中后段可分辨粉色花瓣和绿叶，个别花瓣相互遮挡。两轮按动作阶段截图，未逐帧对齐。regression.png 上排夏、秋、冬，下排打人柳抽枝、树疤、开箱。冬季没有飘落粒子，树上仍可见少量残叶。正交测试相机有菜单遮挡树底，不能据此推定头显取景。

运行 run.ps1 配合本机隔离工程及既有录制夹具，旧版 Trial 2，新版 Trial 3，柳树追加 -Willow。初次旧版连续截两机位时第 17 条回包失跟，v2 起分帧拍摄，未改识别阈值。verify.py 复核构建清单、父提交差异和临时输入还原。BridgeStereoFusion → Tree → ParkTree，Miti360 录制双目和 YOLO 回包，模拟姿态和手势。前后各 174 条，柳 95 条，空帧恢复、A/B/C/D、撤销和复位通过。春季三次均为 16 花 8 叶，夏季 24 叶，秋季运动 24 片，冬季零飘叶。最低可用内存采样 4.22 GiB。未验现场识别、更新 APK 或 PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  c6763cc4287ba03b8e27f4497f6d6ef5089c578d2b3fc2866f49b2e9221f3be5
- Reports/spring-gust-20261221/comparison.png  819829de3d3c6e54aa5884e5f2b11355edc078e4f2a5af387da001475ee8ac66
- Reports/spring-gust-20261221/regression.png  d676b6a4207683199086f2f9c2b09eb078b53111594a1f991fff012704b289f8
- Reports/spring-gust-20261221/run.ps1  b7754f08ee719f8425d644727398ba2b7d0b9405658aeaa8c262bda53ea84ed6
- Reports/spring-gust-20261221/verify.py  d4c024280906129329cb4f257c0efca05a3a1145df81de841b674c26d8e9e8cf
- Reports/spring-gust-20261221/winter.cs  a036b9b7887114f0852af2923aeca843f3d4884fa6b254669e5b02a63f688889
- Reports/spring-gust-20261221/evidence.json  2a12e59b0d325be1d3de08f72b2aed85a9587cab476070217b5f7221a9e7d1ef
- Reports/spring-gust-20261221/season2-foliage.txt  3c6a793e57dfd7a28414662cc198047cb18a0b22fc54a09cea2da417db7325ab
- Reports/spring-gust-20261221/season3-foliage.txt  d77b4e6de03be9ac13aff5cbded5a149fe38ee4efd58e52e5d5592783a35bfb6
- Reports/spring-gust-20261221/season3-gesture-timing.txt  db107ec9b047a8981bb84ce145fc5cc65d31f5ec5da19613b1e41aa862ca7680
- Reports/spring-gust-20261221/season3-public-picf-chain.txt  8fa3655f546937bfde218edf3888ec5a8c66d86e1caabd68c56e052eaf7ee9c5
- Reports/spring-gust-20261221/season3-result.txt  d5c00de22bedf6ab41ca4cca8bf951a85313921d0f36a3f6b422929388bdeb2d
- Reports/spring-gust-20261221/season3-route.txt  2a20c20f32fb4f201dcacf5617ac5753c00c0a8bbfdc7db59e926ea8626578d2
- Reports/spring-gust-20261221/willow3-gesture-timing.txt  070452b187ae5a0beacdb2fad885928ab9782ce1a8d25faf9cdde31d05b05747
- Reports/spring-gust-20261221/willow3-public-picf-chain.txt  db1cbf80da948a3db9a39abefb5ea766d39c0117ad6881a277bdfb07e0fbe8e0
- Reports/spring-gust-20261221/willow3-result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/spring-gust-20261221/willow3-route.txt  2a20c20f32fb4f201dcacf5617ac5753c00c0a8bbfdc7db59e926ea8626578d2
