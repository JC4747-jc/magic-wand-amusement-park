# 六套开发数据的四个标注疑点

来源提交 494a729084eed67983966265ecc1d6701dbaf213。运行 python -X utf8 Tools/recheck_six_flags.py，对照 check.json。固定 queue、visual 哈希与历史预测，逐帧核对原误报漏检。96 张验证图共 134 框，原版及两处候选边界试算均命中 92、误报 13、漏检 42。各套模型不同，合计仅用于核账。没有写入标签、重训或打开封存测试集，未完成独立二审。

通过 Commons imageinfo 按页面编号取宽 1280 预览，逐张看图。缓存位于本地 .codex-tmp/yolo-training/resolve-20261218/<页面编号>.jpg，不发布照片。下列为预览 SHA256。

- [52117486](https://commons.wikimedia.org/wiki/File:Louny_2011_113.jpg) 2843dc9d4a59bc285daec4d64e350356fafd618082ead334f7323b08e957628f。左侧垂耳犬与右侧猫均漏检，保留类别。
- [23228287](https://commons.wikimedia.org/?curid=23228287) d614dfc807f0432839cf02850f4daf14ccbbce4a77789b9c6285a93fb2c39ccf。四把椅子成立，金色椅背有烛台遮挡。延展小框仅为试算。
- [16506855](https://commons.wikimedia.org/?curid=16506855) 41317673994cf8a691b2f0388ea882806d338dbdb3ee4abf06e89e94a013e7fa。statue-figure-20261217 明确包含仪仗，statue-pose-20261218 排除独立武器。试算仅截到手部，原样本无预测，无法据此决定道具规则。
- [458854](https://commons.wikimedia.org/wiki/File:2_Zamek_Krolewski_54.jpg) 原图 800×523 请求 HTTP 429。仅查看开发包中 500×327 和叠框，图哈希见 check.json。待来源恢复或取得更清晰授权版本再核对椅背及壁炉左侧深色家具。

## SHA256

- Tools/recheck_six_flags.py  2c0ba41a84b7491b31a16f2cfa59abe50593a51bf43d121d267ef7bacf8a5eb6
- Reports/six-resolution-20261218/check.json  956b6b931be276167666639b925d821b621092e9720e7f2dedb11f3a64bb102a
