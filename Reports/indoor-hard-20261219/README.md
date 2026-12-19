# 室内遮挡与远景候选 · 2026-12-19 16:53 +08

工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 1ce42f30871815769258f4c1b70a174467031abe。沿用本机 Wikimedia Commons 历史缓存，未下载或上传原图。binding.json 保留作者、来源页、图像地址、摘要和许可字段（缓存记录为 CC BY-SA 4.0，未在线复核）。仅限开发候选，未独立验收，未进入 716 条开发集或训练。

Tools/indoor_hard.py 按已有来源、署名、标识和哈希筛选。Tools/label_indoor_hard.py 对入选图与原有 757 条及本批前序图进行原图及镜像指纹对比，最小距离 16，排除阈值 ≤7。隔离数据只用元数据，未重新计算隔离图片指纹。不同署名或换角度的同一实景仍可能漏检。

8 张图片、9 条标注、49 个框（椅子 37、餐桌 7、沙发 1、盆栽 4）。同一来源组 104812612 在家具与盆栽各一条，后续只可同侧划分。112436286 仅审家具，窗旁植物未作负例。已逐图看叠框，右后小椅背、桌下椅腿、局部座面、圆桌用途和小盆栽仍需独立确认。首次 11 位小数导致贴边框回算略越界，改用 17 位有效数字后全部通过原坐标及类别检查。

Tools/review_indoor_hard.py 校验标签包及图片，生成本机 .codex-tmp/yolo-training/indoor-hard-review.html（952634b9e381）。可附本版导出的 JSON 路径核对回执。Tools/test_indoor_hard.cjs 在临时 Edge 中逐条解码、核对 49 个 SVG 框、测试场景筛选与记录导出导入。已查看 indoor-review.png。测试记录不计入复核。

## SHA256

- Tools/indoor_hard.py  74a70ce456edd5de1bb135d013b469c5f67193f93e1bfad2cd7f9dd140a30062
- Tools/label_indoor_hard.py  f325fb50635005d4990a8b56a4c15d0f9703ae5b22484a8bd94d78be304053d4
- Tools/review_indoor_hard.py  4f24fad8ae4864154f422e0ebf390083b16ec63abff4f430e1937928640553bf
- Tools/test_indoor_hard.cjs  bc3cbbd178791e4658d31eee898d1bf1ef922847ea05b954a1ba0cdc09f7e05d
- Reports/indoor-hard-20261219/binding.json  1ca2c23716444edbf6d171f2d42871ae8e73fd9292bb1348776550f0527baf07
- Reports/indoor-hard-20261219/labels.zip  9ef7911d2c6dfa1de60ae04c3f4d994f1b6310a9c17c234b5abeee494add77ba
- Reports/indoor-hard-20261219/checks.json  fdca3714173bd44600b8b5bceb226cfc189ca1bc8fa8d771d02817321ee73767
