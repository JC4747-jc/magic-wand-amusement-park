# 柱顶远景人物标注

基于 mr/jc 3763f5018eb59182f4da7ccc06ea1edc6fb16c13 和七套合并包 176850d5d5690f4388d0254add08e45aa3169b88c27d68c88eee98be4972f763。Commons 获取 14 张，7 张保留待审，另 7 张各框一个人物，排除柱身和底座。核对原图、整图回绘和局部放大。原始链接、作者和授权见清单与增量包 ATTRIBUTION.txt。遇到 429 暂停采集，待限流解除再取。

按地点分组，材质以建筑资料辅助判断，无现场检测。

- 训练 4 张 [Grey’s Monument](https://www.vads.ac.uk/digital/collection/PMSA/id/159/)
- 验证 2 张 [Melville Monument](https://portal.historicenvironment.scot/apex/f?p=1505%3A300%3A%3A%3A%3A%3AVIEWTYPE%2CVIEWREF%3Adesignation%2CLB27816)
- 测试 1 张 [Nelson’s Column](https://montrealcapitale-simple.pacmusee.qc.ca/en/carousel/5-1/person-3/nelson-monument-0/)

运行 python Tools/extend_statue_far_20261218.py，核验增量文件哈希、像素坐标回算、28 次错误标签拒绝、来源组与镜像近似筛查。仅 commons-13536502 和 inat-photo-770049922 距离 4，逐图确认天空下的雕像与地砖上的虫不同，例外限定此对及距离。合并包本地 .codex-tmp/yolo-training/seven-statue-far-20261218.zip SHA256 daf859588f4fdc0ad4663e8e407a442da07d600e9a5262163ad1e14c450402f1，1482 项回读并检查 CRC。远端仅增量和报告、脚本。

训练/验证/测试 509/107/103 张，共 826 框，117 张背景，历史 94 张隔离。Tools/audit_box_scale_20261218.py 按长边 640 统计面积小于 32² 的框，七套共 4/4/5，石像人物 3/2/1。小框不代表实测距离。每组仅新增一个地点，待独立二审和 PICO 实拍，未训练、未验收。

## 文件 SHA256

- Reports/seven-statue-far-20261218/scale.csv  6ce0bc84a88dbaceb9f95e5a4c944645ee60736dd20fe9a33c5a30c58ffe7f81
- Reports/statue-far-20261218/detail.png  85d60675ec7a7b902ca0b272783de3dcd2da5b6e8a90ae31223be11a00bd0f02
- TrainingData/statue-far-20261218.json  9bfea7bdfb214ef66d69049d9103c2cb3d638f502066f050f3d8ed1ac9243951
- Reports/statue-far-20261218/statue-far.zip  b2d53b118ab1a721474170bfca9694a1659cfb018b870585328d28de81283090
- Reports/statue-far-20261218/review.jpg  95537144f71c1abc8262349495fcfd3f4fb29f6753cdc2cb4a20f70eb10a645c
- Tools/extend_statue_far_20261218.py  f986e5c98d1e41a1305d3d9f4e1aae90a14d190ff5e751ebaba132495eb56e6f
- Reports/seven-statue-far-20261218/index.json  3a619c21087299c1e5df26f993b2ed9c4b097f3125bd90783e96d18c552e39c6
