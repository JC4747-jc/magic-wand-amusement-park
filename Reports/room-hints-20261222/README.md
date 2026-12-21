# 出租屋 · 四行动作提示

父提交 e882a852b53da4679565c6d685c2c03461355023。生产文件只改 ParkController.Hint 的出租屋常规分支字符串。保留数字示例和 Plane 提示，识别阈值、施法时序、手势冷却、透视与资源均未修改。实际操作时张掌横挥，食指画闭合圆。画圈 1 秒、横挥 18 厘米用时 0.2 秒是动作示例。

从保存的 BridgeStereoFusion 打开虚拟测试。使用每次施法时实际 Status 面板的字体、尺寸、排版设置及相同前缀，由 Unity TextGenerator 分别排版旧文字与新文字。[逐行结果](hints.tsv) 以竖线分隔行。四次旧版均为五行，秒数单位独占一行。四次新版均为四行，字号均为 24。

已看 [水彩](Room-A.png)、[极光雪山湖](Room-B.png)、[水母](Room-C.png)、[糖果雨](Room-D.png) 四张编辑器主相机截图。画面为合成手势，黑底无法验证 PICO 真实透视与文字对比度。未在本轮切换第二次 A 或检查真实 YOLO，旧 APK 未包含此修改。

[输入与哈希](comparison.json) · [资源记录](resources.json) · [触发记录](casts.tsv) · [结果](result.txt)。check.py 1 依赖本机原始输入与隔离工程，核对 1860 个生产输入、28 次合成触发和 1840 项恢复。statue.prefab.txt 复用父提交内容。
