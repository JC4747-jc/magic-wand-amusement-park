# 宠物开发集定位核查

2026-12-18 06:52 +08。来源为 mr/jc 4532e1a0fecf8ac2de33f6cf87e0429908be40e9，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。仅发布核查结果、候选点和复核工具。保留原图、原始标注和开发包。未使用冻结测试图片。

按顺序在项目根目录用带 Pillow 的 Python 运行下列脚本。

1. `Tools/audit_pet_scope.py` 核对本地 six-dev-652-20261218.zip 和 5 份清单，输入摘要见 audit.json。104 张 train 含 111 框，16 张 valid 含 28 框。27 张猫狗同框，20 张空标注。6 张遮挡图沿用包内 train 路径，复核页仍标为候选。已查看 6 页叠框图及 31 图的 37 组三点局部图。原有 29 组，新增 5 猫 3 狗仅限 train，proposed 为真。坐标为原图像素，依次为鼻尖、画面左眼、画面右眼。单目参考点不代表双目定位已验证。图号从 0 开始，5、9 注意反光，39 有网格，92 需判断边缘残缺主体，104 注意玩具。未据此改框。
2. `Tools/review_pet_points.py` 读取 .codex-tmp/yolo-training/six-review-654.html（12863ccc9c5a881b06cc6d31d8ea6915a7b8a1b334e7e913821fb97137bf1733）及本机原图，生成同目录 pet-points-review.html（25c698412792d8541bfe795bc33fa3681e3f50d73e570142973f38bdf5314bd2）。可追加导出 JSON 的路径汇总复核结果。点位与检测框共同绑定，旧框回执不通用。
3. `Tools/check_pet_points.py` 在隔离 Edge 配置下检查筛选、显隐、合并、版本、标签漂移及冲突。合成回执通过，已查看本地 .codex-tmp/pet-r1/edge.png 首屏。points.png 为定位局部图，SHA256 ab94f584edb978e7917aa1613d764467a58eb59d32e8dd3ee3404c6b67978978。

独立复核回执仍缺 120 张。未批准训练，未验证 Unity、Android 或 PICO。

## SHA256

- Tools/audit_pet_scope.py  557da0b629fda17516fe63db7f3b2c7e6ec73e7eca7ed3d058abb810f0742f4e
- Tools/review_pet_points.py  dc2b414d5639aa8a92d2f207c087ab1f9c9f7c22c742728a3cc53e372ec329e5
- Tools/check_pet_points.py  a4d8f9cb6c727cbde5c727281c42885ecb64b5217f7d9be0cac3e1417787f0a1
- Reports/pet-scope-20261218/audit.json  ffd48d1ecc0ac127af52214889634a2c5c455088231ddd18408b8dad9dd6a2ca
