# 雕像与青铜兽增量标注

2026-12-19 21:34 +08，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，来源 mr/jc 0fae211debd2d96d2d904758e9aac26da0b83bb1。14 张 Commons 缩略图共 1140424 字节，仅留本机。13 张候选共 14 框，类别 0 Statue 六框，类别 1 BronzeBeast 八框。未分集、独立复核、训练或部署。

## 复核发现

- [新公牛视角](https://commons.wikimedia.org/wiki/File:Bronze_Hereford_bull_by_Brian_Alabaster_ARBS.JPG) 35617038 与[旧训练图](https://commons.wikimedia.org/wiki/File%3AHereford%27s_High_Town_bull_-_geograph.org.uk_-_3084637.jpg) 为同一赫里福德公牛。旧图说明见 TrainingData/statue-outdoor-20261217.json 第 12 条。已记录 keep_with 和 allowed_sides，后续导入须沿用 statue/geo-3084637 组，仅可放训练侧。
- [猎豹](https://commons.wikimedia.org/wiki/File%3ASpeed_2_-_Running_Cheetah.jpg) 按前爪至尾端标注。双鹿 136580934 分开标注，人物不延伸至独立底座。远处 146227067 以整座母子雕塑为一个目标。坐像与底座的分界、虎鼻贴边及小目标需再核。8346330 的说明没有明确材质，暂缓且不导出空标。
- 已看 14 张新图、13 张叠框及既有雕像训练 106、验证 20 张的缩略图。标签归一化与压缩包回读反算通过。新图对 828 条开发记录、12 张整树、7 张青铜兽以及批内共 11949 对，没有触发图像重复或近似规则。公牛例子表明此检查无法排除同物异角度。三批盲审仅核对来源信息和摘要，未读盲审图。材质依据题名、分类及说明，未独立鉴定实物或核权。

## 复现

具备本机历史缓存与六套开发数据时运行 python -B Tools/statue_garden.py 检查回执，再运行 python -B Tools/label_statue_garden.py。首次采集 29173293 读取超时，仅该图延长连接及读取超时至 15 和 20 秒后成功。每张限制 800000 字节，串行间隔三秒。

[清单](binding.json) 包含来源页、作者、许可、类别、坐标、组与哈希。meta 若只有文件名则位于 .codex-tmp/yolo-training/statue-beast-20261217。照片及 check-编号.png 在本机 .codex-tmp/yolo-training/statue-garden-20261219。 [YOLO 标签包](labels.zip) 适用于同摘要的原始缩略图。

## SHA256

- Tools/statue_garden.py  b21ee4ad47c32880f7038377d1321bac616cd68abaf618d156f1d8f6877799b1
- Tools/label_statue_garden.py  e4253e21692935fe7f9fa33510dcba75cc567b7660a6cfd3d476a26be0bc0ccd
- Reports/statue-garden-20261219/binding.json  d3f797adf281c39d26b474158452f764134860e5a70896ddb629ab90b0c01337
- Reports/statue-garden-20261219/labels.zip  04b06fb5a563e33d3a65913c7358eb4946dcfb0accc3746b619aec1058ca0ef7
