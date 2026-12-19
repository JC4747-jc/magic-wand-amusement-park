# 遮挡沙发与密集座椅开发检查

2026-12-19 18:56 +08。开发基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 771bd1e3a1eaa5df448865a2d72f821b6b68226c。检测和评分的 8 项输入已逐一与该提交核对 SHA256。

## 采集与标注

沿用 Commons 缓存分类和许可信息。作者、原页、许可及缩图地址见 [来源和框](../lounge-20261219/binding.json)。14 张共 706963 字节，已逐张查看。7 张共 8 件沙发，另 1 张 12 把单人椅。连续转角按一件，茶几、镜像及背景画不计目标。6 张因模块边界、遮挡或椅子数量不清暂留，不作负例。候客区 78836084 放大到 960 宽核对，左 5、后 3、右 4，侧排交叠扶手边界仍需复核。放大图仅用于阅读，取同一缩图地址的 960px 版本，本地 read-78836084.jpg。已看 8 图回绘 review.jpg，SHA256 44784f017d308d78f4bbb2ff5c07e44e378990d7438128c6dfd1c6a1b84e8b60。

本批标签反算通过，对 731 条开发记录、43 张先前补图和批内共 10927 对指纹未命中。110 张盲审仅比对登记身份和摘要，未查看图片。合并上批 9 张办公椅标签，生成 [17 图 39 框标签包](../lounge-20261219/seats17.zip)，无图片或权重。依次运行 lounge_collect.py --fetch、label_lounge.py、seats17_bundle.py 需要既有来源缓存、放大图及开发档案。

## 真实权重离线推理

compare_six_bounded.ps1 使用 -Seats17 和唯一 RunId，SceneRouter 640、置信度 0.399、NMS IoU 0.7，逐帧核对模型摘要。check_seats17.py 复算同类按置信度降序一对一匹配 IoU ≥ 0.5。各列依次为命中 / 误报 / 漏检。

|配置|办公椅 9 图|沙发 7 图|候客区 1 图|合计|
|---|---|---|---|---|
|原配置|14/0/5|3/3/5|2/1/10|19/4/20|
|716|12/6/7|6/4/2|2/1/10|20/11/19|
|indoor|8/3/11|6/5/2|2/3/10|16/11/23|
|dining|12/4/7|6/2/2|2/1/10|20/7/19|

已看本地 artifacts/six-win-compare-seats17-20261219-1/review.png 的 34 组错误。121494099 前后双沙发三候选均命中两件，原配置只中一件。39268571 木框红沙发被判床或餐桌，83777134 弧形沙发被判椅或餐桌。候客区四配置均漏 10 把，均把低茶几当餐桌。下一步优先核对小目标尺度与类别混淆。未替换权重。

进程退出 0，守护未触发，采样最低可用 RAM 6.059 GiB，任务进程树采样最高 799.86 MiB。开发诊断未作独立复核、训练、设备或场景验收。旧 detail18 运行器摘要对应父提交，复核旧报告使用对应版本。

## SHA256

- Tools/lounge_collect.py  a8631c39a3c83fcadea777b3eae0730ac577e3ab4ac2cca2b68a427b5ee98722
- Tools/label_lounge.py  f8d193253214d7f39087a07781076dba6d3d29afdb76c8b017b5edb2eb1d80b1
- Tools/seats17_bundle.py  a843c772106e79944c09b9c7b6979a83e77115e527841f4de89a446c57ca5ee0
- Tools/detail_probe.py  76e20ac8f4a4de36bd8cfafb1aadde9fbb66996392ea030a881d38a855812f4c
- Tools/compare_six_bounded.ps1  441ed767d3c56cb90a078e3d2fa04fa2860237a78f8fc275e2eeb2eecd8ac55d
- Tools/check_seats17.py  daace03b7e45902ada5c888f0c15088169b8b4089febf00ea1aa9959c3d70fc4
- Reports/lounge-20261219/binding.json  a7bc1829e56f6781b602ef22c259cc5a823eed5b6b457d3a1087fab514f462a1
- Reports/lounge-20261219/seats17.zip  988d7c3b9edabb501e17de10f98c8cf66b67c308bcfe421d766dbdf2fec39634
- Reports/lounge-20261219/labels/room/commons-25266301.txt  d03e64928c7e2a6e2c619def5305280aebe046fb8e287c5f36d639fff42ab8b0
- Reports/lounge-20261219/labels/room/commons-39268571.txt  30492fa5c0bfdc6314e4931a16d0c55024bef656e8c0fa0daa9d16d121c5c475
- Reports/lounge-20261219/labels/room/commons-78836084.txt  3b355b620323c3f723c81e91bad28c1c276f5c906aa222eceb5659d2ff8e1bec
- Reports/lounge-20261219/labels/room/commons-83777134.txt  499d57fe21d9a4c8eb9d11528c4758e2a8b7c5991d6cc3bde7f1fcdd529bd8a2
- Reports/lounge-20261219/labels/room/commons-70238355.txt  a176034d65ec97c7e725fbae50af1d4f3ac94db4a69c887578ca2ecd8009f86e
- Reports/lounge-20261219/labels/room/commons-121494099.txt  e036a1039894b07a5f99d251aaef1c8533cd71df9e0047deab7ae40fafe144c5
- Reports/lounge-20261219/labels/room/commons-34596349.txt  dfba5021e075303d0fe5b19a47e873a4f52f6795ac3f0e3793c85e80ef0a61d8
- Reports/lounge-20261219/labels/room/commons-26693790.txt  d47252f0bde92dd341d9c8a721a3b4ac719af694dbba9c35708c412962691638
- Reports/six-win-compare-seats17-20261219-1/comparison.json  569999ad6f08c38523c5bd02e61253cf9ec6ed120fc908a402daa7ab1a25ea8d
- Reports/six-win-compare-seats17-20261219-1/resources.json  38adf4c91fbc257baf91eb5bb4901d902b8aef880094d476b64e3ed49fcd20f1
- Reports/six-win-compare-seats17-20261219-1/preflight.json  6b8c124cc7874afbbe34f9e4dc2e4505cf4301e0b6add8c92f317e956cf018ce
- Reports/six-win-compare-seats17-20261219-1/audit.json  02378e81ebe6581e187b50b13ba457e12f443f8d0556f908e5686f0888e5a8fe
