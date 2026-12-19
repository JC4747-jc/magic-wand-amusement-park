# 密集座椅逐框复查

2026-12-19。基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 694f48580213b5ae78404a873c75e7b2b504cc1d。输入为该提交的 comparison.json，SHA256 deadae966e1ec734694bc57bcc37c226a40641da914047861eadd26084ab88dc。沿用 640、0.399、最多 8 框，按置信度降序以同类 IoU ≥ 0.5 匹配。只复算开发数据。

104 张训练图中有 27 张含至少 4 把椅子，最多 8 把。78 张评估图中有 43 张含椅子。下表沿用原标签。

|每图椅子数|图数|总框|现用命中|96 图命中|104 图命中|三者都漏|
|---|---|---|---|---|---|---|
|至少 4|6|38|15|17|13|18|
|1 至 3|37|51|37|35|29|9|

objects.json 逐框记录 hit 命中、none 无同类预测、weak 未命中且最高同类 IoU 低于 0.25、partial 其余未命中。密集组现用在 20066529 的暗光条纹餐桌未返回椅子，另 17 次漏检最高同类 IoU 均不足 0.25。6 图都已回绘查看。数据量小，不能仅凭分组断定原因。

## 待独立复核的标注差异

[候客区原图](https://commons.wikimedia.org/wiki/Special:Redirect/page/78836084) 作者 Hang Wang San Laeung，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。来源和旧标注保存在 edge-chair-20261219/supplement63.zip。按可见坐垫和相邻扶手间隔重新画框，左侧 4、中间 3、右侧 3。review.json 的 10 框仅作候选，保留原 12 框和历史得分。若采用候选，三组各减少 2 次漏检，现用仍漏 8 把。该图总座位数超过现用返回上限，但现用仅返回 3 个目标，上限无法单独解释漏检。下一批优先补采暗光条纹餐椅和连续扶手单座，使用不同来源。无盲审、训练、设备或部署变更。

## SHA256

- Tools/chair_density.py  b7c0ba8327bb50fe49dcc08b804b554e0c72a231e6e56cbc8624c9c513c7e9dc
- Reports/chair-density-20261219/objects.json  12416efa8aceddff646708cdf8ac34810a8875656de4aa5492d684692d9412f0
- Reports/chair-density-20261219/review.json  b81d320c16ce9e4bbbc1e7de79d336dd0af34d49e4e8a9e7b47fe5678a59cc1e
