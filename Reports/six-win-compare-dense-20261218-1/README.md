# 出租屋密集座椅难例

2026-12-18 09:14 +08。来源 mr/jc 26e01081ab5ffa8db3eddb3a10720f7260c5a0ea，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。两张旧暂存照片首次在本批标注，定向选择，未获独立二审，未进入训练、正式验证或测试集。保留 HOLD_NOT_NEGATIVE 和原 674 条清单。

[标注和署名](../room-dense-20261218/labels.json) 记录 Commons 页面、作者、许可、源文件及标签摘要。只提交元数据和坐标。每图首框是餐桌，其余为椅子。以可见部分为界，圆桌右缘局部服务台排除，长桌后排椅背分界需复核。已查看原图、标签回绘和 16 框去重后预测图。与 674 条清单比对未见相同图像摘要或项目编号，与其中 115 张出租屋图各做 ORB 交叉匹配，距离 <40 的最多 9、4 对。相似度筛查不能证明地点独立。

|照片|目标|8 框命中/误报/漏检|16 框命中/误报/漏检|去重后误报 8→16|
|---|---:|---|---|---|
|167526092 圆桌|11|8/0/3|10/1/1|0→0|
|51221794 长桌|13|7/1/6|8/2/5|0→1|

同一开发权重 room-win-bunks-20261218-1，场景配置仅调整输出上限。前八框逐值相同。同类 IoU ≥ 0.5 一对一匹配，离线同类 IoU > 0.5 去重未损失已匹配框。新增命中为圆桌 7、8 号和长桌 4 号椅子。仍漏 6 把椅子，长桌右侧墙面误报 chair 0.456。样本量小，不能据此切换生产设置。

复查需要原本地归档。先 python -B Tools/prepare_dense_room.py，生成 .codex-tmp/yolo-training/room-dense-20261218 下的 YOLO 标签和本地回绘。再 pwsh -NoProfile -File Tools/compare_six_bounded.ps1 -RunId six-win-compare-dense-20261218-1 -TrainAudit -DenseAudit（仅新目录）。python -B Tools/check_dense_room.py 将原报告权重路径转为相对路径，原始哈希见 delta.json。历史检查器按对应提交运行。最低采样可用 RAM 5.98 GiB，任务树最大采样 RSS 926.73 MiB。

## SHA256

- Tools/prepare_dense_room.py  00e69dda62db502965d355af66472d3893dfe80c119837cbc24edd69ec659332
- Tools/check_dense_room.py  faa4246b27ddc7b3eac7766cf78810317d1c868c92c2a74b475478aad0f0183a
- Tools/compare_train_dev.py  d3b6659c3ed7df6de8880319779fd4b226aadf8b7d092f2abd828247da27f610
- Tools/compare_six_bounded.ps1  622738a9713157192c31c77f7db2746a9547cc9548d899e58774155baf1f100b
- Reports/room-dense-20261218/labels.json  08d14999ad45c2a90b49e38a30be80dd8734e36ced37a5c58541570ff9da747f
- Reports/six-win-compare-dense-20261218-1/comparison.json  8456a28ef19061872eeff32b456c9babf42967fb7fbb3b0508bb845f53c5d954
- Reports/six-win-compare-dense-20261218-1/resources.json  4e262e2e59fa2cc3977949ed4e49b3ff16d821c942c6ea6079ca6f183e0142f7
- Reports/six-win-compare-dense-20261218-1/preflight.json  0f3321c7e8232fb24ec08d8a4b45b960da99b91e94e412b12a2a84eae601a6ae
- Reports/six-win-compare-dense-20261218-1/delta.json  b9bb1b74efe62ab4c32db7a5440ed5001c4e075ebc31d210a0b18b2d8b1038ff
