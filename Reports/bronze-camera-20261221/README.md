# 石像动画与横挥回放

2026-12-21，源 e2529dfaba6ca4b31580623ac4eba73abb3e1c25。仅验证与测试输入调整，未改正式识别、权重或动画。

![人形石像抬臂与回落，独立检查相机](rise.png)

r5 在 BridgeStereoFusion 通过 TCP 回放实拍双目识别回包，头姿和手关节为模拟。A/B/C/D 分别在回包 5、21、57、67 触发，失追后重新选择并再次触发 A/C。B 手上升 0.4785 米后回位。已查看检查相机三帧，抬手与落手有橙色弧线，星星在回落时消失。

r2 与 r4 在 C 失败。r4 将横挥居中后仍在可达范围内失败，3 厘米每约 42 毫秒低于正式瞬时阈值 0.85 米/秒。旧测试对照用默认构造。r5 的 Park.cs.txt 与 ParkController 同用 continuousPalm，改为居中每步 5 厘米，独立断言每个预定手势仅触发一次。未单独隔离两项改动的影响。两次失败保留原测试与记录。

[青铜兽主相机局部](bronze.gif) 按实测间隔近似播放。v1 为合成输入，A/B/D、回位、中断、失追和重选通过。查看了主相机中段，兽身小且暗，下一步改善动作辨识度。无青铜兽实拍双目验证。

run.ps1 与 statue.ps1 分别运行 v1 和 r5。verify.py 在原机核对四次本地运行清单、结果及还原的 1840 个文件。evidence.json 保存哈希与采样内存。未验证实时推理、真人手势、Android 或 PICO。

## SHA256

- Reports/bronze-camera-20261221/1-result.txt  0e749fe96f63c43419ff7067a6de01172dc6d655a465bc26951416bf54f93bf8
- Reports/bronze-camera-20261221/1-timing.tsv  3edc7deb1ab74a7d24f390b80a79df280ca0bbc21908e0810c338ecc58ac9b99
- Reports/bronze-camera-20261221/2-result.txt  b5f0c2b54d0e61a2aa86cc07651a804b5fd07ed9d4e5338e6bd4a37dc274fb8e
- Reports/bronze-camera-20261221/2-trace.txt  2b71b4eb423bf3954bd04a443c2b363bdf40d27abb716b768d5dc6e8a2daccf3
- Reports/bronze-camera-20261221/4-result.txt  b5f0c2b54d0e61a2aa86cc07651a804b5fd07ed9d4e5338e6bd4a37dc274fb8e
- Reports/bronze-camera-20261221/4-trace.txt  dee16f5777155c87d74c7b462120e66da36da0a003bb1316a06d8d3904a20d4e
- Reports/bronze-camera-20261221/5-result.txt  cdaf7c554e6fca74f42b80d7371fe490c117d32eb33484d64287c98dbf7f979d
- Reports/bronze-camera-20261221/5-trace.txt  c1f187ff1db726cd3ce64a5f5c5de125564c3df193caf4664e0fe4038540671e
- Reports/bronze-camera-20261221/bronze.gif  9a0cdfc010ad6183c0d494c29a34198bbe20871fed289a439aee1bfe81def789
- Reports/bronze-camera-20261221/Centered.cs.txt  a6d1e62c3ff8d96025b83fdf73b92df3f70c50e519374b1761624ab0f0e4463c
- Reports/bronze-camera-20261221/evidence.json  a84f5c97710b5c3f5f914c4d506b964443c745b1e51723b938bc135f10fc740d
- Reports/bronze-camera-20261221/Park.cs.txt  7b85ea292be1b131117a15ec1bc2d06c9f24a859e6b8f70b33d1592aaacabe5b
- Reports/bronze-camera-20261221/Playback.cs.txt  edae85a1c86f1ab60995843849a5cf931a0c7ce40d0620f937c7072c53ae71eb
- Reports/bronze-camera-20261221/rise.png  0869a8756dca043c8725e8a6cd1b85d8a57a49c6143608712a508c11aa887681
- Reports/bronze-camera-20261221/run.ps1  09de276b57a14039854ce2e1d6139bef02ff8696efd90ffacaba977a0bed16a5
- Reports/bronze-camera-20261221/Statue.cs.txt  b38d3287e92e5bb25445980bfcc36f22df496e55c8265ca17a4f8d24900b425f
- Reports/bronze-camera-20261221/statue.ps1  59b40be240d7956380c531f797ddac05553de03ca2594ce75ee1dd7454e56109
- Reports/bronze-camera-20261221/verify.py  ffef2ffbc922ef4c2e86b222d3de250d6bc16ed2cc1dc5d270f5bbae36dcae2a
