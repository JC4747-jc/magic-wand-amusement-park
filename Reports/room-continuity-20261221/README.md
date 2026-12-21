# 出租屋连续手势与失追对照

2026-12-21，源 mr/jc 17516600cf99d0f04b0886bd14ab2117b4b86375。本次只改回放测试。原虚拟测试在动作间等待时停止输入，超过 TabletopGestureRules.MaximumSampleGapSeconds 的 0.15 秒。ParkController.Update 会调用 ResetHandInteraction，ParkActor.EndHandInteraction 对出租屋执行 FinishFantasyExit，保留风格并清除临时效果。未修改生产阈值。

![上排停发，下排持续发送，依次为 B 后段、C 前、D 前、D 中段](comparison.png)

## 虚拟手势

对照来自 [四阶段回放](../bridge-motion-20261221/README.md)。两次运行仅 ParkBridgeRouteChecks.cs 内容有差异。首次新增记录时未进入张掌采样分支，v1 在 B 结束后停发 0.4609 秒，目标仍在跟踪而湖景请求已清除，见 [记录](gap-control.tsv)。v2 使用带当前时间的新模拟张掌样本，间隔内未产生额外施法。最大采样间隔 0.0221 秒，271 个等待样本，B/C 持续到 D 后段。D 后主动停发，0.4561 秒后检查到两者均已清除，仍选中原目标且水彩保留。该时间为检查时刻。

[状态](continuity.tsv)各列依次为阶段、时钟秒、停发秒、最大采样间隔秒、累计等待样本、风格、湖景、水母、跟踪。图像固定区域计数见 [验证](verify.py) 和 [结果](evidence.json)。D 中段湖景蓝色区域 13134 像素，灯区亮色 1396 像素，[停发后](timeout.png)均为 0。重复验证 28 项虚拟触发及状态，未测打火机。已查看对照拼图和停发画面。

## TCP 对照

[生产入口回放](tcp-trace.txt)使用 147 项录制夹具与模拟头姿和关节，BridgeStereoFusion 确认后进入 ParkRoom。59 次有效录制响应对应同一目标，四种效果共存，目标过期、重获、手部单独中断检查通过。已看 [35 度画面](tcp-layers-35-0.png)，水母触手与湖景重叠区 2855 像素均产生合成差异。两轮结束后分别核对隔离工程 1840 项还原。中间一次重复核对遇到 TCP 运行中的临时文件，待退出后复核通过。未测现场 YOLO、真实手势或 PICO。

## SHA256

- Reports/room-continuity-20261221/casts.tsv  a55b97f6817356136504bb0172f6d496492337696d995e8333b7174e8d6501e2
- Reports/room-continuity-20261221/comparison.png  98b492162fafad89a47d3a7febbe5e3a4ca3b9020b28b6463d97852a23204f93
- Reports/room-continuity-20261221/continuity.tsv  05059381e2bb6f48c1570d7e79b87546c0bf679893cb76afac7fe37e852e25c4
- Reports/room-continuity-20261221/evidence.json  30160fa6cedd5bfa6cba100b75d7dce0efab521d8364fdd419385b28b202045b
- Reports/room-continuity-20261221/gap-control.tsv  3a431d6438cc5711625f447456ee6f5cdbf69dfd351fd0a2d1e0f78ebd1d71cc
- Reports/room-continuity-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/room-continuity-20261221/room.png  e9a4a65b2565100f6f938ce9445c097abc432d9e743668cb45f4c326b7251d35
- Reports/room-continuity-20261221/routes.cs.txt  758163c3315b1b4781341cde8404b92040e4ef74238088a88cb245c691ee50f2
- Reports/room-continuity-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/room-continuity-20261221/routes.txt  d624384e5c68a061f4827d203f18f3c72f5b38f895f63eec9a62640468623c78
- Reports/room-continuity-20261221/run.ps1  6b0824cfb5a8f4b8d1678c138833da7f74a636e3aee4de1c061d25443ebfa77a
- Reports/room-continuity-20261221/samples.tsv  c02d5163c50b78a942b77d8d2d384dd12a26ab29afb9915499f88f7a3f120b6e
- Reports/room-continuity-20261221/states.tsv  0dee2a234c9a4d2480a55f1f11fd4b8e8b062f01e75f7fb26e7bab227dbb6ef0
- Reports/room-continuity-20261221/tcp-layers-0-0.png  45540b1163f20fea37e0b21ca58b4a2391c21e8d1f367028009cbc47bd266db2
- Reports/room-continuity-20261221/tcp-layers-35-0.png  cc551613180adbffb7defc4e8a796c107066d36d7607bcc891d161f2dd67dd6c
- Reports/room-continuity-20261221/tcp-result.txt  dc9900dea3b6ba535582b9640c6de02b96e6b1867b971d7a497cbbe0f33b35a2
- Reports/room-continuity-20261221/tcp-trace.txt  f0bfcf0c8936f7c3258cb67abde9d85ccb7a068508f5b0d7ac510936bf483d1d
- Reports/room-continuity-20261221/tcp.json  b5e2aa8de0c89e1ae46230f046cb1376f7d162b0caede0091da5fed884001f0e
- Reports/room-continuity-20261221/tcp.ps1  467aa9cf0f68c005736febb62dd31670af629b06ca34ed20e92b75f38d59b5c4
- Reports/room-continuity-20261221/tcp.py  04dc17e72e7a14e8fd6e907bbc65c7d90175e1844f3e92d5a72ece6cad7ceb11
- Reports/room-continuity-20261221/timeout.png  a4343b62976a9c10dccc8ae82d764cc4227ece17705f170b1ce01d96a616a452
- Reports/room-continuity-20261221/verify.py  2956e75a779a7a1a1f9ccd36509dff5e075de41d8bb974ac5a304581870612b4
