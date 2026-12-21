# 打人柳 · 抽打途中收到空检测

源 mr/jc a24bfcdb84ce00192eab89bb0f87ea6571bb27c0。未改生产代码和配置。生产 scene_profiles.json 的 tree.weights 仍为空。沿用隔离配置 PUBLIC_MITI360_TREE_RESEARCH_ONLY 和本机 YOLOv8n OIV7。该模型在[9 张开发图](../tree-miti-distance-20261221/README.md)仅 2 张命中前景，不具备现场泛化依据。

![Unity 回放与特写](sequence.png)

已看拼图。上排依次为主相机抽打、空检测后显示识别预览、恢复后重新选择和拟合、再次施法的全树特写。下排为下一抽打姿态、发光树疤、封印和宝箱。第二格含 [DeKUT DSAIL Miti360](https://huggingface.co/datasets/DeKUT-DSAIL/miti360) 地面阶段一画面，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，已校正缩放并合成到 Unity 预览。见[来源](../public-tree-miti360-pilot-20261122/README.md)。

## 识别与动画

- 编辑器从保存的 BridgeStereoFusion 进入 ParkTree。重复 000002 双目图，切换 000003 获取模型实际空回复。000003 有树标注，本次使用漏检观察程序行为。手关节和头姿由脚本模拟，禁用自动采集循环，由测试驱动原发送器、TCP 和接收代码。
- [163 条回复](public-picf-chain.txt)不计预热。第 6 帧检查首次丢失。第二次丢失前五组枝条中最大偏角 27.95°。第 52 帧 NO_TARGET 后隐藏并拒绝 B，校准与选中标记清除。第 53、54 帧仍未确认，55 帧恢复同一 ID，重新选择前测得 0°。详见[逐次记录](loss.tsv)。
- 再用模拟指向捏合选择并确认朝向、尺寸，重新施放 A、B，约 0.24 秒内最大角差 36.04°。回正、C 树疤呼吸、D 封印与开箱、撤销和复位均通过。未验动态户外实拍、真实手势、PICO 或生产权重。测试专用脚本未装入 APK。

## 复核

live.py willow 2 与 verify.py 需要本机服务、夹具和日志。r1 等待期可用内存最高 4.96 GiB，未启动服务。编辑器等待期间增加回收和短暂休眠后 r2 达到原 5 GiB 门槛，服务与 Unity 运行最低可用内存采样 3.798 GiB。核对 1858 项打包输入，临时替换一个编辑器检查并加入回放脚本及 meta，合计 1860 项。1840 项已还原。详见[证据](evidence.json)。

## SHA256

- Reports/tree-lash-loss-20261221/live.py  0ed33dab38947011cef11074633b0dbd85d6f6823db056e44f73e6e584b0c622
- Reports/tree-lash-loss-20261221/run.ps1  cd3ddc8d0bc6b0c72a39d3425e3fa10c9170394ec7a4af353261fa9bd4cba54e
- Reports/tree-lash-loss-20261221/TreeLive.cs.txt  74925773093faa0bc916c8f55c0efd637958c44d6231705073a2944ade98d2ba
- Reports/tree-lash-loss-20261221/willow.cs.txt  2767f5d46de6d9562d61965bc0ac69ad33561db31255e64a53a844b1b77e6b51
- Reports/tree-lash-loss-20261221/verify.py  f4d5a4f2afda2e74de5bebd4ceb1ca0dd67656d2b798ad795d657221d790dab5
- Reports/tree-lash-loss-20261221/evidence.json  8a802d2bbc7f17b1cf4ba840b91865362a0f126d92189c879f65d68da4b0cccb
- Reports/tree-lash-loss-20261221/result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/tree-lash-loss-20261221/public-picf-chain.txt  f45dfb351e220da1b568d4f843cf60683ae930ecf9baad8baa8a03fcc72aceac
- Reports/tree-lash-loss-20261221/loss.tsv  e7201682bcc88bf03babdee9a8bfc6aa614d3bdb79c9d77e9357117746113442
- Reports/tree-lash-loss-20261221/willow-motion.txt  68c164c4b88f9487bcc3716e0cd5da2b3ab792bff90afd8d1e4cc17b5776111f
- Reports/tree-lash-loss-20261221/focus.txt  7593989a3716f1034e8d67bbb5e5f23c0b7c72fedea70ab5e9554dfac263a998
- Reports/tree-lash-loss-20261221/gesture-timing.txt  4a3092a702548fadf7a0377c91d0de6b58118ef683f1d8d7b17c626f44b634a4
- Reports/tree-lash-loss-20261221/selection-checks.txt  d0cefd5cea059251e61b53a172decd116653ace6b4c7e4416b0dc70b11c7ecb0
- Reports/tree-lash-loss-20261221/sequence.png  31e03cbf6d19bb032077037458b1d0d8f1a52d8d6c81cf9ba6b3a89f9905553c
