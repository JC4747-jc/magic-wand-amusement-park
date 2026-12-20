# 六场景握拳张开与平面确认

2026-12-21，来源 mr/jc 3879aaa0d51b7e0947ba57499506c97faf0127d6。1858 项 Git 输入与 android-pigment-20261221 清单一致，另加两个编辑器检查输入。BridgeStereoFusion 原菜单进入六个场景，使用 Virtual test 与合成右手，通过 ProcessHandSample 识别后返回。无实时 YOLO、Android 运行或 PICO 验收。

HCI eae26868f857a7607a9fa2973fe9bc88c0260740 的 StudySpec 和 FistBurstGestureDetector 使用 0.04 至 0.55 秒、重复间隔大于 0.65 秒。参考检测器以指尖至掌心距离判断握拳和张开，乐园入口以指伸展比判断。本轮测试约 0.2 秒握拳，未验证实体手势等价性与边界帧。

每个场景测试 UI 中断、失跟、释放时断档、超距、过长、过短，36 组以单帧内合成时间执行，均未识别施法。正常 D 各触发一次。石像和出租屋第一次识别 D 后因未标定拒绝，等待标定期间 D 未触发，随后模拟 20 毫米捏合确认锚点再施法。此处握拳拇指食指距离为 45 毫米，未覆盖握拳同时跨过 35 毫米捏合阈值。植物先画圈唤醒再清除，核对同一选中实例与状态。

已看六图拼图。昆虫金币、宠物爱心、石像莲花可见，植物表情已清除，糖果和树叶在远景较小。未验收完整运动过程。casts.tsv 中 4 为异常输入手势编号，cast 行第二列为场景内轮次，第四列为识别次数，包括两次未标定拒绝。详见 effects.txt。

本机 verify.py 1，采样最大施法间隔 16.52 毫秒以内，最低可用内存采样 4.36 GiB，1840 项隔离输入还原。原始日志在 Reports/park-bridge-routes-20261122/bridge-fist-20261221-BridgeRoutes-v1。

## SHA256

- Reports/bridge-fist-20261221/routes.cs.txt  4e617dcf70cafc118e063891482fc61deeb1f8decefdd6a2a5aab0cef4bc7532
- Reports/bridge-fist-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/bridge-fist-20261221/run.ps1  9b359774bc0d886698a7413708ba90b4c6ea4d20b831a895d5638eabc7a09cb9
- Reports/bridge-fist-20261221/verify.py  fc4bd2191a946966e117e0a50153e688840f4119b334b71089c977c5c4eb6aca
- Reports/bridge-fist-20261221/evidence.json  38c1ce6319489b2aef302f8a2791e7a799c039062c75f00bbffcc6859adcfdc7
- Reports/bridge-fist-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/bridge-fist-20261221/effects.txt  ece11607f5662fa734a163fe3c4c7c52b633ca0c0ab12e59aacf66e97a3a4499
- Reports/bridge-fist-20261221/routes.txt  84f215247078340783aa957675b2ce183213ca727087fd9c98c50bce7025ad7d
- Reports/bridge-fist-20261221/casts.tsv  6a87c9c1ae4add65b8fccf3db726aea44407c5e5e5d35081f82e8ee861ffe473
- Reports/bridge-fist-20261221/ParkTree-D.png  5e95b4638c2677691ff3f076700b53a79b428658a0973ced5f3036f2bd95eba1
- Reports/bridge-fist-20261221/ParkBugs-D.png  7b55f5ccf2169351a08de2b42e362783d54021cf550c0b44591be62a00859008
- Reports/bridge-fist-20261221/ParkStatue-D.png  ae1293f37ea9ed19c39666bb69664c2368aa7d8a58c85fee1f96a30f6dfcf247
- Reports/bridge-fist-20261221/ParkRoom-D.png  36d27ee3a8ff888593c2b65ef03dc3de7625ea12e8425559e3f8741253a9052b
- Reports/bridge-fist-20261221/ParkPlant-D.png  6c150634c40fcae1708cb1f201b51baf6fb73c27cb8ae38cd556fbc404fddeb7
- Reports/bridge-fist-20261221/ParkPet-D.png  eb7c6244c48572c577862855cca0cfc273ef563c37b78adf54c6bc5a74107205
