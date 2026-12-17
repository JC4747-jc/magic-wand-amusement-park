# 垂柳开发验证组 · 2026-12-17

基于 mr/jc 的 3e4f3bb8274288f9d0e2e3a7740b4010f17eed7f。在 [Wikimedia Commons 垂柳分类](https://commons.wikimedia.org/wiki/Category:Salix_babylonica)中筛选 32 个条目，跳过一条没有适配许可链接的记录。查看 31 张实拍，4 张入开发验证，27 张因树冠截断、基部遮挡、边界模糊等留出，不当作背景。使用 Commons 缩略 JPEG，分类沿用 0 Tree。

[增量包](willow-valid.zip) 内含 valid/images、valid/labels 及 ATTRIBUTION.txt。将两个子目录加入[七批核查脚本](../../Tools/prepare_field_labels_20261217.py)生成的 tree/valid，并将署名另存为 tree/sources/willow-valid-ATTRIBUTION.txt。原七批索引不含这四张。树木增量现为 5 train、5 valid、3 test，训练和测试拆分未改。本机已合并并回读 13 对，见 .codex-tmp/yolo-training/willow-valid-20261217/trees-13.zip。

[叠框图](review.jpg)按原图等比缩放并加框，每张分别沿用来源许可。按编号查[清单](../../TrainingData/willow-valid-20261217.json)中的原始页面、作者、许可、像素框和哈希。51299314 为意大利田野，92956066 为索非亚南公园。34656434 湖畔与 80958368 雾雪中的树缺明确地点，无法验证实物身份。四图仅用于开发验证，不声称物种鉴定或独立真机测试通过。

- 核对旧 v4 的 102 个视图及当日已入库的 9 棵树，核查作者名和 Commons 账号。旧 author_keys 忽略查询参数，多个账号的 /w/index.php 路径相同。对该形式解析 title=User: 参数后再与 /wiki/User: 路径比对，未改旧划分。未发现同账号跨组，跨平台别名仍无法排除。
- 对照旧 v4 和当日七批图像，新增四图最小 dHash 距离依次为 20、23、19、22。已回读标签、反算坐标并检查四张叠框。ADB 设备列表为空，无 PICO 双目、距离或训练结论。
- 清单 SHA256 38e4fe0ad15973d2359c8b22536f96e69bd0e50249eae0853e8424f2a43f38d9
- 增量 ZIP SHA256 dcb831bb652593cd89685b645d180e6cea82523519fe4f75029bc1edb7510978
- 本机合并 ZIP SHA256 2cd55ea367714b561cbbf90e0a55f6e7f04bb3fa212bc5ac4c7b97e1dec7f81b
