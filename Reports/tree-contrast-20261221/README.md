# 树识别开发对照

2026-12-21 16:02 +08。基线 ef8a68ffefa2ef1420b67ee20e1b68d96e7336d2。沿用 train_six_transfer 的有界策略，专用入口限制为 tree-contrast 和 tree-contrast-smoke。无打火机、无权重发布。仅开发实验。

按历史来源记录核对作者、页面、许可字段及开发集跨组冲突。16 张均已列为 716 版训练侧，其中 plant/held-55021393 由历史暂存转入开发训练。与三批 110 项保护元数据按键及内容哈希比对无命中，未打开保护图像。未对保护集做近似图鉴定。预检修正了非必填机构字段和本机目录层级。原始素材与训练标签未覆盖。

| 项目 | 旧 716 | 增加负例 |
|---|---:|---:|
| 训练图 / 空图 | 51 / 13 | 67 / 29 |
| 训练框 | 40 | 40 |
| 验证图 / 框 | 8 / 7 | 8 / 7 |
| 20 轮最高 mAP50–95 | 0.79375 | 0.78099 |

来源为 Reports/tree-716-results-20261219/fit.json 和本目录 fit.json。同初始化与参数，批次总数随样本变化。1 轮 17 批和 20 轮 340 批加载核对通过。完整训练耗时 56.66 秒，采样最低可用 RAM 5.027 GiB、GPU 4328 MiB。运行本目录 verify.py 需要原机数据和 .codex-tmp/yolo-training/artifacts/tree-win-contrast-fit-20261221/best.pt，权重 SHA256 cd08ec0ae337b90667296ff78dfceaccbf055c1fb6bbfaa8fdea7424da83497e。样本少，未证明误识别改善，下一步固定阈值重放跨场景开发图。独立盲审、生产接入与 PICO 待验。

## SHA256

- Tools/tree_contrast_dataset.py  3de569a76f9330ff441dc16ab928f9daf658a307828a2613725855ce7e2d05bc
- Tools/train_tree_contrast.py  4f52eb5cb298e81cb9ae7f76046824d19a79fe7342d7f74e6188fa18c9d90731
- Tools/train_tree_contrast_bounded.ps1  41331de10360293e87f7c7db77405319a78458c33b04fed3d4e51e4d1a9cbfe1
- Reports/tree-contrast-20261221/manifest.json  1cfdac6b41c5b68ad10e0ae41e7ba3a023c299420b42179c59410e8fa5a2fbfd
- Reports/tree-contrast-20261221/smoke.json  2a0882a82a1bb2b660fb8fe90a10b6f2c852cd974594bd32468f1361745930df
- Reports/tree-contrast-20261221/fit.json  14dc43fc056b30b2d8ae78a9d17f7f3a624451a77d4d78888bf7babc20f88c9b
- Reports/tree-contrast-20261221/smoke-resources.json  4e425313e4f6de3f5157c46b6571f03fd1bad2b6c2227af4d6144c6db12ff877
- Reports/tree-contrast-20261221/fit-resources.json  5add1120584a34753a8e1b1411dfcfae69a060ede9a98356f5d241382c48027c
- Reports/tree-contrast-20261221/verify.py  86da6e741dfa2d9419c7bcf8fc5c928b64614d6089829b7e312908ac64edc096
