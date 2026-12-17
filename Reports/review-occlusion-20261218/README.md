# 遮挡照片复核页

来源 mr/jc 67d1db828dd4d3ab164276fc8c1fcec4d1a2aab9。需保留旧 six-review.html、对应本机缓存、宠物与餐厅新增照片和 labels.zip。运行 python Tools/review_occlusion.py 生成本机 .codex-tmp/yolo-training/six-review-614.html，SHA256 f353f39886d74ab08bb283a91bacb16154aea982c16f50e3ab69770d6bb29c54。旧页面和浏览器记录保持原样。从旧页导出 JSON 后可在新页导入，需匹配旧队列及每张图和标签的哈希。页面和照片不上传。

首屏只列 11 张增样，按右侧框号可单独查看，再点恢复。全部开发照片共 614 张 730 框，含 480 张训练、96 张验证、38 张候选。新增 11 张都已实看叠框，初查意见按 delta 的 added 顺序绑定，默认折叠。圆桌 8059435 和长桌 52275574 需核近侧椅腿归属，121330894 需核幼猫尾部。未更改标签，未完成独立人工二审。

Edge 无头隔离上下文运行 node Tools/test_review_occlusion.cjs --preview，614 张图全部解码且尺寸匹配，42 个 SVG 框坐标、单框切换、旧记录导入、冲突拒绝、新记录保存与导出、过滤数量通过。旧页 36 张误差筛选沿用历史预测。未运行训练、测试集推理或真机验证。

## SHA256

- Tools/review_occlusion.py  27243aa888757579ccdd9df5afc78c41c7e2541117ab43e9b8ddcfac9caa15ed
- Tools/six_review.html  bca1c21964d1b6f274dc8bbdd0573027bce60539929dda2c1ec82b0885dec8fe
- Tools/test_review_occlusion.cjs  8b8d2253f076114a1ee3157904343b313282bfa62944523ddcd0f6187846788e
- Reports/review-occlusion-20261218/delta.json  0ea4559af62f369185b38510fb5e6086d7161fcb0fc70a99f80002a312f03f12
- Reports/review-occlusion-20261218/visual.json  7c4bf920b1a0e4ae9de2da17ebcb0ed52b9d15c63cc1cfac2e58dde4803d4da0
