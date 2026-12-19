# 室内蜘蛛足端补标与尺度核查

2026-12-19 15:15 +08。父提交 1f80441304f72a4149ec46c64b430348a6de2a55，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。仅开发初标，未并入 [728 复核页](../review-context-20261219/README.md)，未训练或验证设备。

四次新观察查询均出现 curl 28 超时。旧开发目录筛查未产生合适新图。复用 bug-confusers-20261218 已有三份查询缓存，逐份核对原请求和 SHA256，筛选研究级记录中具有 CC0 声明的照片。保留原观察页、署名、许可与图像哈希于 binding.json。按观察、来源、像素近似签名与已有 843 图等比对，串行获取 13 张新照片共 5661401 字节，另有三次图片请求超时。原图、查询缓存与本地预览均未上传。

已查看 13 张原图及本机 .codex-tmp/yolo-training/tiny-invertebrates-20261219/preview.jpg。9 张按可见足端初标，每张 1 个 Spider 框。4 张遮挡、足端出画或与蛛丝混淆，隔离且不生成空标签。低对比、足端与阴影边界需独立复核。长边换算至 640 后，9 框短边均大于 32 像素。没有新增小目标或蟑螂。后续需要有远距离场景信息的照片，避免重复从同类近摄记录筛选。

首次采集用 python Tools/collect_tiny_invertebrates.py --fetch。当前本机省略 --fetch 可离线重放核对 acquisition.json，SHA256 为 ce92995bf7fdfdb74b5e1aba35382011ffbdd8b22bfe4644e744718fea0c14e7。运行 python Tools/label_tiny_invertebrates.py 检查图像绑定、标签包清单、类别、归一化往返和短边统计。

## SHA256

- Tools/collect_tiny_invertebrates.py  5964d5353f56e4b8921884ff6c9c87136d3c24c57e42cea80ac122b6cf70780c
- Tools/label_tiny_invertebrates.py  ce2430bed609637185a35d935916383c4a177d74ca0716c784a12eb94707d2bc
- Reports/tiny-invertebrates-20261219/binding.json  e4b1fd45ddcc9f68242fe3b35177d663a80fc914e35c9207a39f886763c2a5ce
- Reports/tiny-invertebrates-20261219/checks.json  bd4f9e1bd04b7b60b98ade5b708be55d5aac9d53142b9caf0e8aed0d031f0a19
- Reports/tiny-invertebrates-20261219/labels.zip  aa146e25cf329654696e840bf2abd701fb5d999b3fa3fc847034891a281592b9
