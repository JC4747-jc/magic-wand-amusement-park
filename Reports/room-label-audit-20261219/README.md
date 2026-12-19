# 家具开发集座椅可见性核对

2026-12-19 18:18 +08。工作基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，报告来源 mr/jc 8504e1ba71d3f4e7a1ad3124d23abfd20880870b。

先运行 Tools/room_label_audit.py，再运行 Tools/room_visibility.py。沿用本机训练环境及原数据路径。前者生成 94 张训练图的叠框缩略图和 inventory.json，后者校验清单、两版 comparison、25 张开发验证图哈希及真值，复算同类 IoU ≥ 0.5 的匹配。图和框从 0 编号。视觉判断由助手查看后记录，脚本只重算统计，未做独立盲审。

- 逐张浏览训练缩略图，共 266 框。7 张 chair/couch 混合图已放大看，12、63、64、66、78、87 的单椅与宽沙发区分合理，4 的近侧座椅受遮挡。未发现足以改标的明确类别对调。未逐框排除漏标。
- 高度占图高 ≤20% 的 55 个训练椅框已单独查看，其中 48 个主要可见椅背，另 7 个有其他部位或无法判定。高度仅用于筛查，更大框也可能只露椅背。
- visibility.json 的 valid 依次为图片、框号、相对高度、分组、indoor 命中、dining 命中。较高框 12/23 → 14/23。小框中，主要露背 2/3 → 0/3，带扶手 1/1 → 1/1，不确定 0/1 → 0/1。两次均为 15/28。丢失的两个椅背都来自 commons-76375327，无法据此泛化。
- 不修改原标注或替换权重。下一批优先补不同来源的正面低对比椅背、桌沿遮挡和空座间隙，先查重与复核。110 张盲审图未参与，无训练、场景或真机验收。

## SHA256

- Tools/room_label_audit.py  2fc68994af8ee55994a7141586e6c06a7882d7d9d6cfb2e51927f0ae346c9cfc
- Tools/room_visibility.py  c3c297b54e34e3418de36db3f2b63851e84bc93ece521539c9102a2de46a559f
- Reports/room-label-audit-20261219/inventory.json  b52ba0dae2c0c022bf5ec7bd0be0f96b4b56f94c62f32177e8ea825cfc018240
- Reports/room-label-audit-20261219/visibility.json  9b985127f4dc2ddca84b233d3068f7252bf5536c0958cfeab82aa9cabcb0b5b1
