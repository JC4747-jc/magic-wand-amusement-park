# 乐园横挥与跨动作冷却

父提交 0aa172e947cd52162835c2e5366d8a1f4660ddf9。HCI eae26868f857a7607a9fa2973fe9bc88c0260740 的 README 写 1.5 m/s，BridgeTest 场景、SwipeGestureDetector 和 StudySpec 为 0.85 m/s，采用后者。只在连续张掌的 Park 路径增加相邻有效样本速度、XZ 水平占比 ≥0.65、横挥和跨动作派发间隔 ≥0.5 秒。保留起始 0.35 秒暂停采样识别、张掌、整体轨迹 XZ 比例、10 cm、0.1 秒、平均速度、直线度与跳变检查。无参路径不变。世界坐标和样本时间与原 XR 局部坐标、帧时间存在差异。Reset 清除冷却，本轮只证明连续输入下的间隔。

2026-12-21 Unity 6000.0.33f1 隔离 Editor 执行 run.ps1 -Checkout <核对过的源目录> -Run，随后 python verify.py 2。v1 先测单动作，v2 删除未用副本，加入全局冷却和交替动作。1857 项来自父提交，另有规则文件和两项隔离测试输入。恢复 1840 项，最低可用内存采样 4.22 GiB。evidence.json 记录源输入、日志与原图哈希。

64 Hz 模拟左右各 9 组，boundary.tsv 为方向、条件、次数、最后触发秒。速度 .84/.86，水平占比 .64/.66，纵深、单帧跳变，间隔 31/32/33 帧。mixed.tsv 为捏合与横挥交替两种顺序各三个间隔。24/24 通过。原 BridgeStereoFusion 虚拟测试六场景，持续张掌双向 12 次均单次接受且观察到特效，UI、丢失、间隔、超距、竖移、静止共 72 次零触发。最大正例采样间隔 18.47 ms。湖景和梦境用 B 直接准备。复看石像和出租屋收尾，卷轴文字可读，湖景仍偏小，水母位于右上。其余画面没有人工验收。未测完整 A/B/D、多次重置冷却、实时 YOLO、Android 和 PICO。

## SHA256

- Assets/Scripts/MagicMR/TabletopGestureRules.cs  93b18b15863ceebb0fe2ae6b074a3c67fb37565777beba7571ba3d7838f1039b
- Reports/swipe-boundary-20261221/run.ps1  e201932f008fb626eef20b4e10f58041cc84445eaacdd56f43336ef63f67a1b6
- Reports/swipe-boundary-20261221/verify.py  d66f207a64cb0ba2b6b2073709a617e6f0a97faf27e6e0384f3030477bf24b88
- Reports/swipe-boundary-20261221/routes.cs.txt  e6faf64836f64699620b10e139f74e7ba93d7a23a01b5c1aa39fd6b7dcebc9e1
- Reports/swipe-boundary-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/swipe-boundary-20261221/mixed.tsv  76b76e68a7389fa3458907b50ddb1f6746958a7fa4b4d70a54b4d0f49f56ca0c
- Reports/swipe-boundary-20261221/boundary.tsv  f9bec5ede87f32ead3b755d5e337c084446654565173baac7d280bbe5c775e0a
- Reports/swipe-boundary-20261221/swipes.tsv  b0e27a5f04476d6e2961e0745872fc146f60c1761872d098105274692429e1e4
- Reports/swipe-boundary-20261221/effects.txt  b0b2b3ecaa79e9977653c2654e2ae24894261169c7d65fce9acf635f476107b0
- Reports/swipe-boundary-20261221/routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/swipe-boundary-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/swipe-boundary-20261221/evidence.json  f28e927dfaba7e2a6d5ad2230808ea6358079fc0db4ead48e7e4e0ba9eb1ffdb
- Reports/swipe-boundary-20261221/ParkRoom.png  ec0bffa87e96abd592a44f6209fee9578faee3f4851f98c70c835e8a76091f18
- Reports/swipe-boundary-20261221/ParkStatue.png  78d4ba5d49f295ce2327135b4e059f8f7ee841fd9ab09931f583ce48ed93b396
