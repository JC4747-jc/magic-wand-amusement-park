# 树木魔法 · 本机 YOLO 联调

来源 17813f5fdcef28dd340bb9f3e3b2e53743578395。本次只发布隔离测试工具与证据。生产 tree 权重仍未指定。测试用 Miti360 000002 和空目标 000003 的标定灰度对及左图，固定姿态与模拟手，Unity 从 BridgeStereoFusion 的 Tree 按钮进入 ParkTree。沿用场景发送器、TCP 和接收器，测试适配器替换头显采集，手动传入配对图与姿态并调用 Receive。CPU 回环服务用独立配置加载 yolov8n-oiv7.pt，未读取预录回包参与识别。模型仅供研究。

四季树 r5 接受 237 条，打人柳 r2 接受 133 条，均另有一次预热。首个目标轴深 1.660 米。第 6 帧空画面，第 9 帧恢复同一实例。逐帧查验时间戳、帧号、模型哈希、置信度、跟踪与动作事件。春风 16 花 8 叶，柳枝两帧最大角差约 33 度。两轮最小可用内存采样为 3.245 GiB。最长发送间隔分别 662 和 549 毫秒，包含同步测试与截图开销，不能推定持续实时性能。

![树疤](04-scar-detail.png)
![宝箱](07-treasure-detail.png)

本地 comparison.png 和 regression.png 已目检，状态文字与识别预览遮挡部分树冠，冬季仍有残叶。含照片的拼图只留本地。未验证头显视野、实际手势、移动目标、生产权重、Android 或 PICO。

## 复核

在原工作区按 live.py season 5 和 live.py willow 2 的参数分别运行，新运行需另选编号并对应更新 verify.py。依赖现有隔离工程、服务目录、标定素材和权重。verify.py 核对 1858 项基线、测试覆盖项及 1840 项恢复。原始 live.jsonl、事件与截图在 D:/MagicMRSourceCandidate/20261120/.codex-tmp/miti360-hci-模式-canopy-live-20261221-模式-r编号，哈希见 evidence.json。服务与资源记录在报告下同名运行目录。

四季树 r1 同帧预热和确认造成失跟，r2 等待过久，r3 连续截图超过刷新间隔，r4 截图导致定位过期。r5 拆分预热并在新回包后拍菜单。柳树 r1 宝箱诊断阻塞，r2 将诊断与近景分帧。生产失跟阈值未改。

## SHA256

- Reports/canopy-live-20261221/run.ps1  674636793c0e1c5297e223e203b44a70e17f8e3496190d517ab8ca91f672d2c5
- Reports/canopy-live-20261221/verify.py  d8e281c9d1f0dbf108d993164ac3ae2dd6a06225c159afbc9e2b5a9a9d77a93f
- Reports/canopy-live-20261221/live.py  9563fb5f73402ccda6093ae816b158af3a82053452b23a5d44891fd513eb0010
- Reports/canopy-live-20261221/winter.cs  a57e42785be6221d8805ab6e1cc1f8ce61963f8701931ec56074ee96a1b276b9
- Reports/canopy-live-20261221/willow.cs  88a2e6e745ea598ee73cf7f91150901125a281775391a80069b4eadf57bb475d
- Reports/canopy-live-20261221/TreeLive.cs.txt  5a7f06d404913c4eaf54d2701526dd0beaf094999e8c878e66d93d281dc5dcd5
- Reports/canopy-live-20261221/evidence.json  91030a306b0fbe7e2ffc1fc6ab78094fe690347f2501eba9889273da3e347b3b
- Reports/canopy-live-20261221/04-scar-detail.png  2c56f27972cab5cdec9c50a3b045b4d962c2507c72d1d378ff5f31711d4098e9
- Reports/canopy-live-20261221/07-treasure-detail.png  6eb88d1e6339894311bef08730d0bcbf854aab5799a66c0928a174cf4cba0b5c
- Reports/canopy-live-20261221/willow-motion.txt  77b7f0997947fc889420748c96f8e4682bd9150d3801e4c945f85c07947c5c72
- Reports/canopy-live-20261221/season5-foliage.txt  d77b4e6de03be9ac13aff5cbded5a149fe38ee4efd58e52e5d5592783a35bfb6
- Reports/canopy-live-20261221/season5-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
- Reports/canopy-live-20261221/season5-gesture-timing.txt  ee61480e595ea53c1a19ae3e456d38cbae1928827b8c39f5f5a2149e6de6a44c
- Reports/canopy-live-20261221/season5-public-picf-chain.txt  423176bd924baeee90267f9505a8b3d32118813a2dd677306c55595c8f055137
- Reports/canopy-live-20261221/season5-result.txt  9d968cf1d21ee45109616ad949d036b26921a3273efc348d3b6d7b17462cb5cd
- Reports/canopy-live-20261221/willow2-route.txt  1cdb1e1132a5b49d1792a6c1e383812873968a3a20ddfce4a3281c9377931f3a
- Reports/canopy-live-20261221/willow2-gesture-timing.txt  dc74f13963959a46e80a890d4ff6b26435ddce259293db0a68a35dffbde9e431
- Reports/canopy-live-20261221/willow2-public-picf-chain.txt  bd7859f1f11daeb7a7c51017df2989cb2a1777033648b8f49db93c0389f35fe5
- Reports/canopy-live-20261221/willow2-result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
