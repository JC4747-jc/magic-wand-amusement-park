# 在 Unity 里预览出租屋动画

1. 在 Unity 6000.0.33f1 打开项目，保存当前工作后通过 File → New Scene 选 Empty。用空场景可避免同时运行项目里的设备代码。
2. 点击 Unity 顶部 ▶ 进入播放模式。选 MagicMR → 出租屋动画预览。这个窗口只在编辑器运行。
3. 点击「聚拢」查看 0.82 秒的掌心粒子，点「展开」查看 1.68 秒的湖面，点「水母」查看 3.40 秒的触手。拖动进度会暂停。点播放后用倍速滑杆调到 0.25 慢看。
4. 切换全景、掌心、湖面或水母，调节放大和侧视角。近景主体尚未出现或已经离开时自动显示全景。关闭窗口或退出播放模式释放预览。修改速度和镜头只影响预览。

![第一排为五个动作，第二排含回拖和全景，第三排含自动全景和 40 度侧视](preview.png)

## 验证范围

2026-12-21，父提交 805c555984dbb9fc0d8298502a8a11323692ac0c。独立预览场景使用项目里的 RoomPhotoTransfer、湖景材质和水母预制体。掌心固定，水母在 2.05 秒后出现是预览编排。实际 B 和 C 独立触发。窗口没有接入 YOLO、真实手势、透视摄像头或头显。实际应用仍从 BridgeStereoFusion 进入。

Unity 编辑器批处理 r2 以 1866 项输入运行。直接调用窗口的渲染逻辑，15 帧检查包含两次回拖、三次自动切换、水母相位差、两组侧视对照。已看拼图。关闭后活动场景与预览场景数保持原值。同步检查原有 TCP 回放与合成手势，B 28 帧、C 20 帧，隔离工程 1840 文件还原。最低采样可用内存 4.12 GiB。未手动点击桌面菜单，未验证用户主工作区的其他改动，未重打 Android 或测试 PICO。

## SHA256

- Assets/Editor/RoomSpellPreview.cs  2322ba96b6c9026b80343ab4968980299ae4992cbd75c8b3580575b81c1a6204
- Assets/Editor/RoomSpellPreview.cs.meta  c579e029faea21c89c533762bddccef00f2fa6b03c281017fe83f3657a3a89ad
- Assets/Scripts/MagicMR/RoomPhotoTransfer.cs  51a518cfc7eab36459ac9194ec8f4474ede1399982541d130ea09405a7730aaf
- Reports/room-scrub-20261221/run.ps1  cc66f5b0aa2a0ecfeb44ff990c3d09ad8e29088930909a2675380ebfe861f1fd
- Reports/room-scrub-20261221/capture.cs.txt  15d2b5c9a6c7de99cb8e6c6a464440f6cd95400bc7c3d1fb04713ecf5616c94d
- Reports/room-scrub-20261221/verify.py  ba3f7e1dacd095fd110926306b47ec5d48c15488dd15e2b5208942dd1180d179
- Reports/room-scrub-20261221/result.txt  dc9900dea3b6ba535582b9640c6de02b96e6b1867b971d7a497cbbe0f33b35a2
- Reports/room-scrub-20261221/trace.txt  d5b87230d4925ca305fbf8a9438a0f6dc1864857c3f1e6ee416c81f63ac72630
- Reports/room-scrub-20261221/preview.png  da9a8ae6193924b897c9cd423b7d2c2cb45d9ebbdc3570271d75fe56f25d1a56
- Reports/room-scrub-20261221/evidence.json  37f4287437ccb0e6558061fac6ca93fd2fd12c7f7b3c6dc22bfe95d897e30395
