# 铜兽开发样本初标

2026-12-19 21:55 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 ff4f2aeb21d0114de910acf05fe89558eb2621ac。

从 Commons 已缓存的分类和作者元数据选取12张新照片，共869146字节。每张的来源页、作者、许可和哈希见 binding.json。图像与回绘保留在本机 .codex-tmp/yolo-training/bronze-animals-20261219。运行 Tools/bronze_animals.py --fetch 获取缺失图片。Tools/label_bronze_animals.py 复核来源及标签。历史暂缓图分别按 Commons 和 Open Images 元数据核对。

看过12张原图、66张现有铜兽开发图缩略图和8张回绘。8张各标一个 BronzeBeast，类别编号1。按可见动物轮廓框选，排除独立底座。犬的前腿在画面下方截断，猴子坐垫按支撑物处理。铜质判断主要依据 Commons 分类，仍需复核。149027775 群雕重叠，16288035 远景难计数，45068313 马头局部遮挡，35142238 带动物纹样的器物，四张暂缓，未作负例。

与915条历史记录及本批互查共11046对，无近似提示。压缩包回读、8框像素反算和输入摘要通过。图像近似筛查不能证明实物独立。未改变既有786条清单，未分集、训练或独立验收。ADB未发现设备。

## SHA256

- Tools/bronze_animals.py  6bf0578120559d079e7f3880764a1f4ef37ed40129db416c7d48fe9deeffc3a5
- Tools/label_bronze_animals.py  755d74d5b0c33e702bc6bdf294b10b3639572da6157b2601aa7b7577384688e9
- Reports/bronze-animals-20261219/binding.json  80c445a5fb9071b0f0d8bcf71696e7477c8ec7029011c9699cc1fcef65a7501e
- Reports/bronze-animals-20261219/labels.zip  c1c9a34a199e29d72f16fdca9cb069efefc706ad0d315b4967bef9e220c424cc
