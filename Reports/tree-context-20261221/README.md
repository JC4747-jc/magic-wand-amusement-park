# 树木模型跨场景检查

2026-12-21 15:46 +08，源 da732957cc27ac00374e6997d0159d0f12296d82。生产配置 tree.weights 为空。[716 开发集](../tree-plant-716-20261219/README.md)的树木候选已完成 20 轮，51 张训练，8 张验证。本次只读另外五个场景的 88 张开发验证图，逐个检查图像、模型与清单摘要。未使用独立测试或盲审图片，未启动训练或部署。

Tools/tree_context_bounded.ps1 -RunId tree-baseline-context-20261221，复用 compare_tree_miti_distance 的单工 CUDA 限额与作业保护。按精确 Tree 类推理，640，置信度 .399，NMS .7，最多八框。共 440 次。采样最低可用内存 5.486 GiB。运行 verify.py 需要本机图像、权重与 716 清单。

|至少一框 ≥ .5 的图片数|虫 16|宠物 16|盆栽 11|家具 25|石像 20|合计|
|---|---:|---:|---:|---:|---:|---:|
|candidate|2|1|2|2|4|11|
|confusers|0|0|2|2|1|5|
|prior|6|7|5|3|6|27|
|r2|0|1|2|2|2|7|
|oiv7|0|0|1|0|4|5|

未穷尽标注 Tree，不能由此计算误报率或据此选定上线模型。未经过立体定位、实例跟踪或 Unity 手势。逐张查看至少三组权重出框的五张原图并核对坐标。同图不同框不保证指向同一物体。

- 四组项目权重在 eccb080e57b2aac5 框住浴池左侧盆栽，在 157378488 框住沙发后水培绿植，在 79056416 框住左侧插花或中央桌花。122142852 四组均框到石十字架上部。
- 50353448 有真实背景树冠，且右边界截断。保留为范围待定，不能直接作整图负例。
- 后续宜从训练侧独立查找上述相似物体，再对照近距离小树召回。这五张留在开发验证侧，不能加入训练。

## SHA256

- Tools/tree_context.py  5a23bf6aac721ae506b8986f56c976a3f2f9b6faa14601d35c06529101f0a893
- Tools/tree_context_bounded.ps1  8181d41335e43b9e3ecb34cd5ddb46d1459866ee2faaed370085daff69b541d5
- Reports/tree-context-20261221/plan.json  06ff90c19bd3f028d0eacc77672b99ee324883f4802450b1f68a950334c5d087
- Reports/tree-context-20261221/report.json  b05cce73e6d884c3d93cf57603613fb3c539b105fc7dc72b6b54563a7dfe7831
- Reports/tree-context-20261221/resources.json  9f60bcb2e0e8c83bcbab3f5785cd4cd773c6b53447097208665c13d7acfc51ca
- Reports/tree-context-20261221/verify.py  0cd77b6c42e9cf4682b19b2692c8016d76a9497ac3da762cbd97852deeb82ff4
- Reports/tree-context-20261221/checks.json  6b0c70ae2acf70ab4731eb650b1860618f9232612652cdab58481a8a2614b350
