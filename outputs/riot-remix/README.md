# Riot Remix · 打火机动态拼贴

先打开 [离线试看页](remix.html)。点击下方主图定位到对应组合，按空格播放或暂停，按方向键逐帧查看。「看原图」会暂时隐藏拼贴，「看拼贴」返回选中的帧。每行亮格标出这一层当前使用的素材。

[动图](remix.gif) · [八张主图](eight.png) · [局部对照](before-after.png) · [实拍原帧](../collage/109-548.jpg) · [全景效果](collage.png) · [PICO 测试包](../../Builds/Android/MagicMR-Riot-Remix.apk)

试片使用 109 号 PICO 左目录像第 548 帧。Unity 在同一张实拍图上用运行时的着色器和时间序列渲染了贴上、持续重组和揭下。画面中的手和相机固定。试片约 14 秒后循环，头显中会一直变化到再次施法或失去目标登记。

## 在 PICO 4 Ultra 上运行

测试包为 **Magic MR Riot 1.1.0**，版本号 13，包名 `com.yn.picmagicmr.riot`。与原 Riot 版签名一致，安装后升级原 Riot 应用，Prism 独立保留。

连接 USB 并在头显上允许调试。在项目根目录用 PowerShell 运行以下命令。若电脑已在 5005 端口运行原检测服务，跳过最后一行。

```powershell
$adb = 'D:\Unity\Editor\Data\PlaybackEngines\AndroidPlayer\SDK\platform-tools\adb.exe'
& $adb devices
& $adb install -r .\Builds\Android\MagicMR-Riot-Remix.apk
& $adb reverse tcp:5005 tcp:5005
.\.venv-yolo\Scripts\python.exe .\object-detection-demo\tcp_server.py --headless
```

保持连接，启动 **Magic MR Riot**，授权相机并启用手部追踪。头显相机 JPEG 会传给连接的电脑用于定位，打火机轮廓和拼贴在头显上计算。

1. 让蓝色打火机竖直、静止，露出大部分外壳。两眼看清目标后自动登记，等左上角出现 **Ready**。无需竖拇指或点火。
2. 在打火机旁约 10–15 厘米处，用右手比 V 保持 0.35 秒。伸直食指和中指，弯曲无名指和小指，拇指远离食指。摊开手掌后看到 **Remix**，手可以移开。
3. 等约 13 秒观察第一轮八张主图。右手四指握拢，拇指朝下保持 0.5 秒，当前拼贴会定格并揭下，保留定位。完全揭下后再比 V，会重新排列素材。

若显示 **Waiting for PC on 5005**，检查 PC 服务和 USB 反向端口。**Hold blue lighter upright** 表示等待定位。**Show the blue casing** 表示已触发但暂时缺少有效的双目轮廓，露出更多蓝色外壳后观察是否恢复。

## 画面与验证

- [图集](../../Assets/MagicMR/Materials/RiotAtlas.png) 有八行，每行八款。底纸、上层剪报、下层色块、胶带、主图、剪贴字、顶部涂鸦、外围线条各自切换。一层用完八款后才重排。主图每 1.6 秒换一次，外围线条约每 0.49 秒换一次，六套配色通过斜向撕纸过渡。
- 左右眼共用同一套素材和时间轴，分别计算可见区域。定位沿用 YOLO26n v9 和双目跟踪，未引入 YOLOE。此版针对蓝色打火机，依靠蓝色和肤色估算遮挡。强反光、同色背景或大幅转动可能让拼贴漏边或暂时隐藏。
- Unity 已验证比 V、摊手后再次触发、反向揭下和六组种子各一分钟的图层序列。离线试看页以每秒 18 帧播放，253 帧共 110 种组合，其中 87 次只换一个图层。GIF 为抽帧版。
- [录像抽样](replay.csv) 的 151 个左目候选框中，135 个能拟合外壳轴线。该结果仅衡量已筛选候选框的轮廓拟合情况。当前未连接头显，仍需在真机观察双眼是否重合、移动时是否跟手、手指遮挡和帧率。

## 工程入口

- [RiotSequence.cs](../../Assets/Scripts/Perception/Stereo/RiotSequence.cs) 控制切换节奏和素材顺序。[RiotDemo.cs](../../Assets/Scripts/Perception/Stereo/RiotDemo.cs) 接收右手手势和双目画面。[RiotPaper.shader](../../Assets/MagicMR/Materials/RiotPaper.shader) 合成八层图案、亮度、网点和遮挡。
- 在 Unity 选择 **Bridge → Build Riot Collage APK**，仅在构建副本中注入组件。包名和版本设置在构建后恢复。
- 需要重制图集时，在能加载 sharp 的 Node.js 环境执行 `node Tools/Riot/atlas.cjs`。原始剪报保存在 [Xerox.png](../../Tools/Riot/Xerox.png)。
- 用 Unity 批处理方法 `RiotReview.Render` 更新试片和静帧，再运行 `node Tools/Riot/preview.cjs` 校验序列并生成 GIF。`RiotDemoBuild.ReviewAndBuild` 会额外运行手势与序列检查并构建 APK。抽样回放需要工作区的原录像帧和 `.codex-tmp/collage-rois.csv`。
