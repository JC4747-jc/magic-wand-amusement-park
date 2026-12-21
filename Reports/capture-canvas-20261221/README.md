# 采集卡牌入袋 · 两场景实测

父提交 95d2e715da2e5a0e795caa04b49787df544a18f3。在本地打开 [逐帧对照](preview.html)，保留同级四个帧目录。选择场景后可拖动或播放，按卡牌位移在起终点连线上的投影取样，间隔不代表实际帧率。页面脚本已用 Node 验证 28 个图片路径。

CaptureTo2D 的缩放由 1−p 改为 1−p³，p 为原有平滑位移进度。保留原弧线、倾角和时长。以复位帧为背景，测量首次超过 90% 投影位移时 RGB 差异包围盒。DesktopCaptureDemo 从 8×8 增至 24×23，SampleScene 从 20×20 增至 57×56。已看新版中段和入袋前画面，仍为场景自带方块。四轮记录的可见区间约 1.48 秒，终点误差均小于 0.1 像素，最高抬升各约 57 和 51 像素。完成和中断复位的 UI 像素相同。重复请求、暂停时播放、禁用重启、换目标均通过。桌面用按钮回调，Sample 用 API。

Unity 编辑器隔离工程按 run.ps1 -Checkout 指定校验工作树，-Run -Tag r1 或 r2 分别测原版与新版，另加 -Sample 测第二场景。首次运行 r1 直接使用当时的原文件，现脚本改从同哈希 baseline.cs.txt 取原版。每次临时替换一个编辑器测试，使用原有 UI 和捕获纹理，读回时临时切到 ScreenSpaceCamera，随后恢复 Overlay。深色背景为检查所用。verify.py 在本机对照四轮记录和父提交的 1858 项构建输入，已还原隔离工程 1840 项。最低可用内存采样约 4.12 GiB。

## 14 个场景与验证包

[旧验证包](../android-fringe-20261221/README.md) 场景表覆盖计划 14 项，另含实验 ForestBlockout。包内没有本次缩放改动。以下区分本次与历史验证，所有项目仍需相应设备验证。

|场景|已有范围与缺口|
|---|---|
|DesktopCaptureDemo、SampleScene|本次本地 UI 渲染，未测实际相机、AR 或后台|
|BridgeStereoFusion|[七案例 28 项](../pet-distance-20261221/README.md) 使用模拟输入，现场 YOLO 和手势待验。打火机暂停|
|ParkRoom|[湖景水母](../lake-overlap-20261221/README.md) 录制输入及模拟手势，待验透视定位|
|ParkPet、ParkPlant、ParkTree、ParkBugs、ParkStatue|同上七案例编辑器回归，待验现场锚定和各动作，树权重待核|
|BridgeStereoPoseFusion、BridgeStereoRepair|[历史切换](../scene-cycle-20261221/README.md)，尚需验证姿态仅旋转、修复入口隔离|
|BridgeTest、MagicMR|历史切换仅支持启动和卸载结论，生成器和旧手势仍需专项验证|
|VstTest|编辑器启动不足以确认头显透视和显示切换|

## SHA256

- Assets/CaptureTo2D.cs  054b66f80be4e6fddf8f9a3044a4a87fb5fe0a617c712ff7a7f87e621713cc67
- Reports/capture-canvas-20261221/baseline.cs.txt  5932d612670bd32f45d39f029c74e95437bf119e80c6ef3f4ba0bd1f6dbbddc6
- Reports/capture-canvas-20261221/Replay.cs.txt  9341a9a51c03ed9f7352a4d4c63394328f43b2f516c35fa1699f84b07894f0c3
- Reports/capture-canvas-20261221/run.ps1  0ea7c5565779ef3d984435c4ed17b87089dab248fd8ad115a5a134a70dbb3b20
- Reports/capture-canvas-20261221/verify.py  d1558950f224d6593c37040ee26bca4a0dbc2c97107c259f7b1c6d1730d0cbb9
- Reports/capture-canvas-20261221/evidence.json  8ce8e5a0b3ea11bb81c1e5caccef1cbfaaf1cfa4185adf3e7b27c47d7ca05cf0
- Reports/capture-canvas-20261221/preview.html  3f13fabcb504eaaa64136e68c8cb61459a711bbef66589af5affeebdefe3a647
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r1/canvas-0.png  140261b9d2aa3bca5d3a8e14f491eddef60859e99a00a4b45178097f5fc79813
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r1/canvas-1.png  7129dfd51d3e51c740120b484d2622103c054c6f4b14e459166c349d158422e9
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r1/canvas-2.png  560729a849bffb850d6cc1da641d8cf7672fcae55a58b21d2cfeb09595e62b6d
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r1/canvas-3.png  e5b001acc1600eeea528900335a82bcc5864eafdab37c194275c0b17268e6adb
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r1/canvas-4.png  6c5f7fad03aeb3fe916214278a5351d53c6c0d373327c1a36b5c45bd92c966be
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r1/canvas-5.png  5ebdb3e9e182448a3c1b2efbe930c703b06d5750ea221157ece6911c01dc4add
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r1/canvas-6.png  5ebdb3e9e182448a3c1b2efbe930c703b06d5750ea221157ece6911c01dc4add
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r1/captured-card.png  174a2136964f336a925f1617bf5febd3a25fa589a0f524be6e1470c59c664b56
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r1/result.txt  3854649beffb0e767bd2d2a9d541441e08d557e26758ece92f0a1d320a3fb1f4
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r1/reset-source.txt  6afc33e02080a6abceca3f98d3ed937c51059af99dbfff6ffb86b2c6dd864114
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r2/canvas-0.png  7d655782b2b6ce47005dd679be53d5dd523f2e82cadef7893189ea4e97a46475
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r2/canvas-1.png  5ee7678f85b617e0e2c48e4844f7b443db3c74df9288435052146e17bf638223
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r2/canvas-2.png  7f223b70c3a79f3f61efa35ba7f641b8a54c2149b3acf8734c97c7e957b5cf9c
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r2/canvas-3.png  2eb52f752bb8edf7eca65cf23b751a2345dcffad65c683092f03420eac2936f9
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r2/canvas-4.png  837ef4a9a33100af82c2e967ecf0cdab75e6ea6f292c1c74e6b506ade4a25cb3
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r2/canvas-5.png  5ebdb3e9e182448a3c1b2efbe930c703b06d5750ea221157ece6911c01dc4add
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r2/canvas-6.png  5ebdb3e9e182448a3c1b2efbe930c703b06d5750ea221157ece6911c01dc4add
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r2/captured-card.png  174a2136964f336a925f1617bf5febd3a25fa589a0f524be6e1470c59c664b56
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r2/result.txt  3854649beffb0e767bd2d2a9d541441e08d557e26758ece92f0a1d320a3fb1f4
- Reports/capture-canvas-20261221/DesktopCaptureDemo-r2/reset-source.txt  6afc33e02080a6abceca3f98d3ed937c51059af99dbfff6ffb86b2c6dd864114
- Reports/capture-canvas-20261221/SampleScene-r1/canvas-0.png  b1afd3e907a2fd4f65c1c25c22d55b98ac7043ad9e4c7e87a5a83f439591e546
- Reports/capture-canvas-20261221/SampleScene-r1/canvas-1.png  f8059c959e03f74b1dcfe8e2f0e60ec12633c1e67d55037ad7894ba6e72abb22
- Reports/capture-canvas-20261221/SampleScene-r1/canvas-2.png  517936db87cb2de7fdb17df78928a311805e7672fe10918579bd7dd0198db29e
- Reports/capture-canvas-20261221/SampleScene-r1/canvas-3.png  c39db62018bd84d1a6a7f9353493deb18d764d0dd7796cc5e84de397f17c0284
- Reports/capture-canvas-20261221/SampleScene-r1/canvas-4.png  1112b6d42f59695882fc7f20bd2eecdb0545e506b19d03e13e7d5c60076ff606
- Reports/capture-canvas-20261221/SampleScene-r1/canvas-5.png  423e80105be73dbf41dd4ba3e133f85087368404fa48603e5477da54c3a38327
- Reports/capture-canvas-20261221/SampleScene-r1/canvas-6.png  423e80105be73dbf41dd4ba3e133f85087368404fa48603e5477da54c3a38327
- Reports/capture-canvas-20261221/SampleScene-r1/captured-card.png  72cca314c0946a46b1ef409608e8f95a56db0ef15bb9c2a18554f81580b6ce67
- Reports/capture-canvas-20261221/SampleScene-r1/result.txt  bdc9ba08a8dd255268fb1a63f6b5af0808aee0d2f13bc4a2d280f3c48ca94301
- Reports/capture-canvas-20261221/SampleScene-r1/reset-source.txt  cfeddb90ad3411753d9d8d4cd7925093db2c585c78a312f288bf864a62aebb40
- Reports/capture-canvas-20261221/SampleScene-r2/canvas-0.png  855dffbd5a9c779d7a5374d0ab2ef4eaa1681b8671f70dc2b91b1c0857f00ccf
- Reports/capture-canvas-20261221/SampleScene-r2/canvas-1.png  f416c41254ecedb3aa418cde2ac5006a19b9781fccdacf0adce40d7a0c5a813a
- Reports/capture-canvas-20261221/SampleScene-r2/canvas-2.png  a2e7dac4c6aee8e90997205e5445e2573aa4dc7c2a8f2fc67c331b5565d2779a
- Reports/capture-canvas-20261221/SampleScene-r2/canvas-3.png  743b1954e000c7c4a122f23285d0287ccc978107f48d57310a278fff9f52a024
- Reports/capture-canvas-20261221/SampleScene-r2/canvas-4.png  749100419dc26af6d729b781858f0e9529355e8f7fbaea2c8d071e6024ad4dc1
- Reports/capture-canvas-20261221/SampleScene-r2/canvas-5.png  423e80105be73dbf41dd4ba3e133f85087368404fa48603e5477da54c3a38327
- Reports/capture-canvas-20261221/SampleScene-r2/canvas-6.png  423e80105be73dbf41dd4ba3e133f85087368404fa48603e5477da54c3a38327
- Reports/capture-canvas-20261221/SampleScene-r2/captured-card.png  72cca314c0946a46b1ef409608e8f95a56db0ef15bb9c2a18554f81580b6ce67
- Reports/capture-canvas-20261221/SampleScene-r2/result.txt  bdc9ba08a8dd255268fb1a63f6b5af0808aee0d2f13bc4a2d280f3c48ca94301
- Reports/capture-canvas-20261221/SampleScene-r2/reset-source.txt  cfeddb90ad3411753d9d8d4cd7925093db2c585c78a312f288bf864a62aebb40
