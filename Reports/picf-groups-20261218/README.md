# 拍摄组、标签与同源照片核对

2026-12-18 +08。来源 mr/jc c4d2c744117c948ff57570db865837892dc45d78，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。原数据、分组与模型均未修改。无头显或新增实拍。

## 开发包

644 个图片条目，训练候选 548、固定验证 96。按原文件、完整 RGB 像素和缩略图比较。仅在比较时忽略成对的中性填边，128 位横纵亮度差中至多 24 位不同、32 像素方形缩略图 RGB 平均绝对差不超过 16 的正向或镜像图列入复核。阈值是筛查经验值，不能排除所有裁切、变焦或同一地点的泄漏。未读冻结测试图像。

- 52,608 对训练与验证图未命中字节或像素重复。初版因黑边把蜘蛛 733186495 与衣鱼 710617067 配成一对，复看原图可区分。调整填边处理后，唯一跨集候选 759942165 为墙上多足长腿的蚰蜒，710617067 为有三根长尾丝的衣鱼，轮廓和背景不同，保留原划分。
- 训练内部 6 对来自同一组 larva-robot 的 4 帧。抽看 0033 和 0304，标尺相同、物体位置有变化，整组保留在训练侧。
- 原始清单与源文件、衍生文件和空标签的 SHA256 对上 6 对宠物图。抽看 0f731adcd7458c2b 和 df547ecbec4313ca 的两个版本，分别为电视前的狗、遮阳伞下的狗。虫类负例与宠物正例分别供不同检测器使用，均在训练侧。links.json 仅摘录原始清单中核对所需字段。后续换分组时按 final.json 的 keep_together 成对移动。不能把 644 条计为 644 个独立来源，也不能把虫类空标签直接用作通用宠物背景。

## 采集与测试

额外校验历史模拟六套标注流程中的一份两图包。只计入 unassigned 项，未参与开发包。重读会话和原图，按 JSON 回执重建标签和清单，逐成员核对 ZIP。3 组新测试和原有 3 组标注测试通过。临时测试覆盖同地点两次采集、跨组重复、重压缩、镜像、尾部元数据变化、重复会话以及替换图像、回执、标签、清单和添加多余文件。

```powershell
python -B Tools/test_audit_picf_groups.py
python -B Tools/test_label_picf.py
python -B Tools/audit_picf_groups.py --dev .codex-tmp/yolo-training/six-dev-644-20261218.zip --capture .codex-tmp/device-capture/six-loop-1218 demo-1218 .codex-tmp/six-loop.json .codex-tmp/six-loop.zip --out .codex-tmp/groups-check.json
```

--capture 可以重复传入，每次按采集目录、组名、导出 JSON、复核 ZIP 的顺序。每次最多 32 个会话，组名由采集人员提供，输出保留同组会话，不自动分配集合或批准训练。下一步优先解决既有待议标注，真机采集与独立复核另行记录。

## SHA256

- Tools/label_picf.py  e474fafd049f23f67492de55e17e2b85c18ee322922a3f7b517d4f9874ca4cf5
- Tools/audit_picf_groups.py  df82d049b750df5956e39efa62990fa6660f9539c58dda0e0309111f05593299
- Tools/test_audit_picf_groups.py  00e57147d398e53e48540857a510c5c5afe45caa172a05991215a4423f2760ef
- Reports/picf-groups-20261218/links.json  c8102e477a463cd2221c662b99430ac841576e2cce206a1ac9e9739bebea9e00
- Reports/picf-groups-20261218/final.json  8065b323276518609f901c31889b16b1c28d26b986e8f17be8f361a45eb8b1c9
