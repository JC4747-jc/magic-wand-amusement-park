# 14 张暂缓蟑螂照片的来源复核

2026-12-19 17:48 +08，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 ced279c2b3502c98c608f1e0d1d62b2c7b5a8e8f。

逐项核对 iNaturalist 公开 API 的观测编号、照片编号、媒体路径、署名、隐藏状态和照片许可字段。14 张照片共 13 组，12 张 cc-by，2 张 cc-by-sa。每项与历史清单吻合。另核验本地原图、开发图、候选标签的 SHA256 和 14 个蟑螂框的像素坐标回算。内存中分别更改编号、许可、署名、隐藏状态、标记和地址，6 个异常样例均被拒绝。

[照片模型](https://github.com/inaturalist/inaturalist/blob/ac620762f0ab0466d1348fa12a9f6ff86013fdd4/app/models/photo.rb#L28)引用[许可模块](https://github.com/inaturalist/inaturalist/blob/ac620762f0ab0466d1348fa12a9f6ff86013fdd4/app/models/shared/license_module.rb#L5-L14)，该提交将两种简称映射到 4.0。API 没有逐图返回版本，线上部署和拍摄时适用版本未核实。网页返回 403，后续如取得逐图明确版本的元数据再核对。未做许可批准，未更改 725 条开发数据、独立队列或权重。

本地从仓库根目录运行 python Tools/verify_inat14.py。原始响应仅保存在 .codex-tmp/inat14 下，batch 为 binding.json 中 api 地址的返回体，photo 和 license_module 为上述 GitHub 源文件原始字节。在线数据可变化，复现固定批次需匹配 inputs 摘要及原有本地数据。交付仅含精简字段和验证脚本，未上传照片或完整响应。

## SHA256

- Tools/verify_inat14.py  cb1b8843e237b2b1dfc82b53ac6a4f1710ca879b54617b09fa67fde6f2aba68b
- Reports/inat14-20261219/binding.json  e0a38e53ffc727b8aaa9b4a041c6fb919cdaf2df821819226f6a89ca1d9f7f66
