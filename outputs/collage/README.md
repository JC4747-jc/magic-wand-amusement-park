# Riot Print · 打火机拼贴

[原画面](109-548.jpg) · [拼贴全图](collage.png) · [原尺寸渲染](native.png) · [局部对照](before-after.png) · [动画试片](pinch.html) · [PICO 测试包](../../Builds/Android/MagicMR-Riot-Print-V.apk)

## 贴上和解除

让摄像头看清竖直的蓝色打火机，等待左上角出现 **Ready**。将右手靠近打火机约 10–15 厘米，右手比 V，伸直食指和中指，弯曲无名指与小指，拇指远离食指。保持 0.35 秒贴上图案。右手收拢四指，拇指朝下保持 0.5 秒即可揭下，保留定位。再次比 V 只负责贴上。单次动画约 0.58 秒。不要操作点火部件。

- **Waiting for PC on 5005** 表示需要连接检测服务。
- **Hold blue lighter upright** 表示尚未完成双目定位。保持物体静止并让两个摄像头都能看到它。
- **Printed** 表示已开启拼贴且收到近期双目轮廓。
- **Show the blue casing** 表示已触发但没得到可靠轮廓。先露出更多蓝色外壳，效果会自动重现。

测试版开启自动登记，关闭原有的虚拟打火机、检测框及其他魔法。无需竖拇指。原主场景文件不变。新包与 Prism 独立安装。

## 运行

在项目根目录打开 PowerShell，连接开启 USB 调试的 PICO 4 Ultra 并允许调试。

```powershell
$adb = 'D:\Unity\Editor\Data\PlaybackEngines\AndroidPlayer\SDK\platform-tools\adb.exe'
& $adb devices
& $adb install -r .\Builds\Android\MagicMR-Riot-Print-V.apk
& $adb reverse tcp:5005 tcp:5005
.\.venv-yolo\Scripts\python.exe .\object-detection-demo\tcp_server.py --headless
```

如果 PC 服务已经运行，跳过最后一行。保持 USB 连接，在头显里启动 **Magic MR Riot Print**，按提示授权相机并启用手部追踪。与之前跟随版一样，相机 JPEG 会传至已连接电脑的检测服务。拼贴蒙版本身在头显本地计算。

## 试片与运行原理

试片取自 109 号 PICO 左目彩色录像第 548 帧，原始尺寸 640×480。当前 v9 权重给出的目标框为 (273.5,82.4) 至 (308.8,182.0)，置信度 0.904。保留了未经修改的 JPEG。局部对照和 1920×1440 全图采用高分辨率重渲染，真实背景仍来自同一张原始照片。浏览器试片可以点击或按空格切换，并能拖动查看 13 个阶段。

演示继续使用已有检测器和双目定位。RiotStencil 在投影附近根据蓝色外壳估算中心、倾斜和可见区域，保留左右眼各自的局部遮挡信息。RiotPaper 将摄像头亮度、纸纹和网点合成在目标深度处的透明平面上。图案中心跟随打火机，使用固定印刷图稿。检测不到足够的蓝色、两眼轮廓差异过大或数据过期时，会隐藏拼贴。

这个版本针对当前蓝色打火机。没有接入 YOLOE 通用实例分割，肤色保护为近似判断。大幅翻转、强反光、同色背景及快速遮挡可能导致边缘漏出或暂时消失。原录像没有同步右眼，因此试片仅验证二维合成，真机的双目对齐、手势成功率与帧率仍需验收。

## 工程入口

- Unity 菜单 **Bridge → Build Riot Print APK** 只在构建副本注入 RiotDemo，打包时临时切换包名为 `com.yn.picmagicmr.riot.print`。
- 静态拼贴用 Unity 批处理方法 `RiotDemoBuild.BuildPrint` 打包。原有 `RiotDemoBuild.ReviewAndBuild` 用于动态 Remix。
- 印刷图稿见 [RiotPrint.png](../../Assets/MagicMR/Materials/RiotPrint.png)。如需重新生成，可在有 sharp 的 Node 环境运行 `node Tools/collage_print.cjs`。
- [抽样记录](replay.csv) 按两段左目录像每 7 帧取一帧，使用 v9 最高分检测框，仅保留置信度至少 0.7、高度 29–275 像素、宽高比不超过 0.65 的候选。`fit` 表示能否估计外壳轴线，不能代表分割精度或双眼合成成功率。
