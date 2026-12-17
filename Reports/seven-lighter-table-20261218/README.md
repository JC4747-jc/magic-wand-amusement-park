# 火机桌面及密集摆放复核

基于 mr/jc 8db4c3f7925d8c80ecb6ed6c9121d493eb3684f2 及七套合并包 daf859588f4fdc0ad4663e8e407a442da07d600e9a5262163ad1e14c450402f1。筛看四份清单 107 条待审记录，复查原图、放大密集区域和回绘，从 lighter-eval-20261218 与 lighter-scale-20261217 两份历史 HOLD 中转入三张训练候选，保留此前暂缓原因。其他条目继续待审，不作负例。旧清单只作来源追溯，不能作为额外图像重复导入。

- [8 个并排火机](../lighter-table-20261218/commons-66990590.png)，按外壳分割相邻实例。Damsonymous，[原图](https://commons.wikimedia.org/wiki/File:Briquet_Clipper.jpg)，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。
- [木桌翻盖火机](../lighter-table-20261218/commons-136208910.png)，含相连盖子，排除投影。Andrew Fogg，[原图](https://commons.wikimedia.org/wiki/File:Zippo!_(109398258).jpg)，[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)。同款造型可见于其他照片，未发现相同来源组或重复图。
- [深色平面上的 14 个火机](../lighter-table-20261218/commons-21909826.png)，两排各 7 个，右侧大号绿色算一个，排除倒影。Dangelin5，[原图](https://commons.wikimedia.org/wiki/File:Encendedores.JPG)，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。回绘和拼图中照片的标注版沿用各自原许可。

运行 python Tools/extend_lighter_table_20261218.py，回查两份原始清单、图片及标签哈希，23 框坐标回算，12 次损坏标签拒绝。原向和镜像 dHash 最近距离 12。输出本地 .codex-tmp/yolo-training/seven-lighter-table-20261218.zip SHA256 59f51ba330ef0d8ead9525b2d43e27a200a6161c799652b86ed6abcdd8ca774a，1489 项回读及 CRC 通过。远端发布增量、脚本和报告。

七套 722 对图签，训练/验证/测试 512/107/103 张，849 框，117 背景，94 张继续隔离。火机 37/12/13 张，66/11/11 框。Tools/audit_box_scale_20261218.py 长边 640 面积小于 32² 的火机仍为 0/0/0。新增 22 框来自两张陈列照，不能代表 22 个独立场景。缺远景、自然桌面和 PICO 实拍，待独立二审，未重训火机或更换权重。

## 文件 SHA256

- Reports/seven-lighter-table-20261218/scale.csv  46a2b03906783add2cff4d2dfe6b335c841a2e8c3eb76594b400ec55c446dd88
- Reports/lighter-table-20261218/commons-21909826.png  881add8676a592565f97d7e35dbbbe228f09d1eafa3b5222ded40b9657e3feb3
- Reports/lighter-table-20261218/commons-66990590.png  419471f210ae3aced5571c9aab17f1778f3fe6f16cbbcfb281917fca6c7a1dc4
- Reports/lighter-table-20261218/commons-136208910.png  70da914887a6ced6aca7535b0537a07aabc2090d8ff2ca1a6b36bebe7a7fab54
- TrainingData/lighter-table-20261218.json  4da1c7b567091a314bfdcf2eff24f176da9affdfef81c231e6145065317b7f6e
- Reports/lighter-table-20261218/lighter-table.zip  08bcf628be4050ffef480ecfe8d110ce2b51b8cfd571d04a634014a46595e6ac
- Reports/lighter-table-20261218/review.jpg  5e6722bfb551921b79afdeaafe17b3f149e189306243c96d0d81d4a001a33e71
- Tools/extend_lighter_table_20261218.py  e36b2ed31167984a2967b40aff6f162195771334e9619bc6b8c7a2f77f8d5fe2
- Reports/seven-lighter-table-20261218/index.json  535af75448ac29a7d4ded7afc147772b8bed8b8533c6dbe2d20c4f151a2ec87c
