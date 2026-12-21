# 打人柳动作与选树恢复

2026-12-21，源 mr/jc 02f62eb31fadb25795d491f1b746efc8a491ab8b。以 [Android 清单](../android-spell-20261221/candidate-input.json) 为基础，另用编辑器测试脚本。BridgeStereoFusion 接入研究专用树木 YOLO 和录制双目输入，头姿和手势为合成。生产树权重仍为空。

![Unity 画面与局部检查](sequence.png)

已查看拼图。树冠细枝在远景偏暗，近景树疤符印与七枚金币可见。B 抽打中人为插入失追时测得 27.94°，第三次有效观测后恢复跟踪，角度回零。将定位横移 0.60 米后旧选择清除，重新跟踪时不自动选中。邻树和原树的重新捏合测试通过。未覆盖两棵实际近树、真实手势或 PICO。

[DeKUT DSAIL Miti360](https://huggingface.co/datasets/DeKUT-DSAIL/miti360) 地面阶段一，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，校正缩放后用于 Unity 预览。
