# 青铜兽新实拍与标注候选

2026-12-19 17:19 +08，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，来源 mr/jc 24e128f17e95b3ca78d709224f79c83ede04216e。7 张新取得的 Commons 缩略图共 525227 字节，逐张查看。仅 4 图 5 框进入待复核队列。原725条、验证侧6个青铜兽框及92隔离不变。没有训练、推理或接入生产。

## 来源及范围

[来源与像素坐标](binding.json) 记录逐图作者、照片页面、图像 URL、许可、来源类别成员及本机元数据文件摘要。类别来自 statue-beast-20261217 缓存，未重新核验网页、实物材质或雕塑权利。curl 首次连接超时，其余遇 Schannel 吊销状态错误。改用 requests 默认 TLS 校验，限定 Wikimedia HTTPS、禁止跳转、逐张限800000字节。运行前可用内存约7.8 GiB，C盘约135 GiB，D盘约345 GiB。获取和核对均串行，未上传照片。

|照片编号|内容|处理|
|---|---|---|
|7864170|双狮|前后两只分别框选|
|103819491|跃马|含马蹄和尾巴|
|165932792|羚羊|含角尖，排除底座|
|7763740|母狮|含上卷尾巴|
|37913767|犬|雕塑边界待核|
|183546884|鹿|背景石雕范围待核|
|151002406|马德里狮|截断与同地重复待核|

后三张不作负样本。类别顺序 Statue、BronzeBeast，标签编号1。逐文件回读YOLO坐标，与像素边界误差小于0.000021。对原757条和室内新增9条去重后762图及本批前序图计算原向和镜像感知指纹，最小距离14，排除阈值≤7。隔离侧仅比对元数据和摘要。已查看59张历史青铜兽缩略图和新图回绘，同一雕塑异角度或翻铸件仍待独立核查。

## 本机复核

在项目根目录用既有 Python 依次执行 Tools/bronze_field.py、Tools/label_bronze_field.py、Tools/review_bronze_field.py。首次获取缺图才使用 --fetch。打开 .codex-tmp/yolo-training/bronze-field-20261219/review.html，导出 JSON 后作为最后一个脚本的路径参数。Edge 首次按普通 img 查询超时，改查 SVG image 引用和实际解码宽度后四张500像素图、2/1/1/1框、空记录导出及版本摘要通过。暂无独立复核。

本机 review.html SHA256 fee2c43bda467eaaa0f891b60114a2d3a6d8eb94ced787a735fc68e64199ec03，review.jpg 7f038509f54b3cb77b0f059380a9d987e0e5a70c7bbc54011a043b0e254f3cbd，上一层 bronze-old-qc.jpg f15028d774e90a24e61ec584e71fd8b3c63467d67aaffb57547986b458c11f85。

## SHA256

- Tools/bronze_field.py  fd4aa5fa9f765a33774c0bc5ca47a6a61ca5301e38f07b7fc68ba8d6a590a799
- Tools/label_bronze_field.py  9f4b586ef45b4f5dc34e1afa749063aabf996223c054f0ea9649792a03757251
- Tools/review_bronze_field.py  fd21f83fc7107499ac1e42d8de24523badeca372dc2f4419f0f9d53e29814027
- Reports/bronze-field-20261219/binding.json  6308b5de58fd84a569c783fc3ac7a5db85c078977e9194f1778cb0f2a786f6b3
- Reports/bronze-field-20261219/labels/commons-7864170.txt  7f73a70c16abb203f4d782316fd357c65734f3e1d4e6e78304f862fcd846c315
- Reports/bronze-field-20261219/labels/commons-103819491.txt  6f4f480e2cddcfab9afb44e5c9ae012919e29305165e0d3a4fca5ad443857a31
- Reports/bronze-field-20261219/labels/commons-165932792.txt  fd3a8d1c53628e101ecfbe628ea059a9d4f56faf9a6bcdbfde4e1729b9420640
- Reports/bronze-field-20261219/labels/commons-7763740.txt  388ae99eced00fe89f658a0a924f2160d10d65b7383f3be889311831d1a35a56
