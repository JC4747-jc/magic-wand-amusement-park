# Magic MR Prism 测试说明

[离线动画对照](Prism.html) · [中间帧与终态](comparison.png) · [PICO 测试包](../../Builds/Android/MagicMR-Prism.apk)

## 先看视觉一致性

用桌面浏览器打开 Prism.html，同一时间轴对照五种效果。点击单个物体放大，再次点击返回。拖动滑块、用左右键逐帧查看或按空格暂停。每个效果有 96 帧，按每秒 24 帧播放，前 2.15 秒完成变换，后半段观察终态。图片和脚本全部内嵌。

| 观察位置 | 测试要点 |
| --- | --- |
| 开场 | 比较五列的金色扫光、蓝色外壳和暗部层次 |
| 碳化 | 看燃烧边界能否从局部扩散，金属头保持可见 |
| 生命化 | 检查表情、眨眼和呼吸，观察底部是否稳定 |
| 变花 | 看原外壳变绿、收窄和叶片展开是否连贯，关注顶端与花心的衔接 |
| 放大和内部结构 | 比较底边位置，在同样倍率下检查剖面打开时机和零件可读性 |

## 头显独立演示

在项目根目录打开 PowerShell，连接开启 USB 调试的 PICO 后执行。包名为 `com.yn.picmagicmr.prism`，可与原跟随测试包并存。

```powershell
$adb = 'D:\Unity\Editor\Data\PlaybackEngines\AndroidPlayer\SDK\platform-tools\adb.exe'
& $adb devices
& $adb install -r .\Builds\Android\MagicMR-Prism.apk
& $adb shell am start -n com.yn.picmagicmr.prism/com.unity3d.player.UnityPlayerActivity
```

进入后自动循环，独立演示不需要实物或 PC 推理。将头部正前方对准下方按钮约 0.9 秒，观察金色进度条。也可用右手柄扳机确认，未对准按钮时按扳机切换下一项。

- BASE 恢复原型。EMBER 碳化，ALIVE 生命化，BLOOM 变花，GROW 放大，INSIDE 内部结构。
- AUTO 恢复循环。切换时前一个效果先收回，然后开始新效果。
- TRACK 需对准约 1.65 秒，进入实物模式。低头对准 GALLERY 可返回。
- 独立演示中模型按约两倍实物尺寸显示并轻微转动，方便看清材质。

## 实物跟随

项目沿用原 v9 检测服务、双目深度和跟随逻辑。保持 USB 连接，在已设置 $adb 的同一 PowerShell 窗口中执行。已有服务在运行时只需执行端口转发。

```powershell
& $adb reverse tcp:5005 tcp:5005
.\.venv-yolo\Scripts\python.exe .\object-detection-demo\tcp_server.py --headless
```

选择 TRACK，允许所需相机权限，将蓝色打火机竖放，等待定位。右手在目标附近竖拇指约 0.3 秒，召唤后张开手。手靠近物体约 20 厘米内再施法。

| 动作 | 演示 |
| --- | --- |
| 右手捏合后松开 | 从手部位置估计碳化起点 |
| 食指画闭合圆 | 生命化 |
| 握拳再张开 | 变花 |
| 双手张开后向两侧拉开 | 放大至 1.72 倍 |
| 双手靠近后再拉开 | 展示内部结构 |

测试版关闭横挥躲闪，无跳跃。跟随版在定位失效时会隐藏演示模型。新包的相机授权、PICO 平台配置、双目重合度、帧率和手势触发尚未在真机验证。

## 实现范围与复现

同一套 PrismInk 着色器处理模型表面、花朵及剖面。当前逐像素处理针对虚拟模型表面，没有接入 YOLOE 轮廓分割、透视像素重绘或实物消隐。变花收窄、放大及遮挡时可能露出原实物。离线动画是 Unity 固定机位渲染，不能用于评估跟随延迟。

编辑器中打开 Assets/Scenes/PrismGallery.unity 并 Play。数字键 0–5 切换，空格自动播放，左右键旋转。TRACK 入口仅用于双场景 APK。Unity 菜单 Bridge → Build Prism Demo 可重新打包。导出网页使用 Unity 批处理方法 PrismDemoBuild.ExportReview。默认场景和原程序包名保持不变。

构建环境为 Unity 6000.0.26f1，Android arm64，开发签名。APK SHA-256 为 `7AAFA657A10008ACF6539E57FEFFB0CFDE8E78012D4F3B8F92291F7EE9E270BD`。
