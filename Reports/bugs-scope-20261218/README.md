# 虫类开发集检查和双蜘蛛候选

2026-12-18 06:35 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，mr/jc 来源 6b045b0a6b3d0a1e5962e663128c1ff59d824bff。两份 TrainingData 来源清单与该提交逐字节相同。运行 python -B Tools/audit_bugs_scope.py，输入 .codex-tmp/yolo-training/six-dev-652-20261218.zip，SHA256 3b291be6fb6e5715ada012730489b624e9f19b65de6df24a61645a2c8dfcac31。

已看 .codex-tmp/bugs-r1/ 下 0.jpg 至 7.jpg 全部 198 张叠框。训练 182 张含蟑螂 63、蜘蛛 77、空标 42，开发验证 16 张含蟑螂 8、蜘蛛 7、空标 1。配对、类别、归一化边界、逐图字节唯一性通过。两份来源表覆盖的 57 张已逐项核对训练画幅、标签哈希及类别，含 66、103、106 三张盲蛛负例。其余未逐一核验来源。缩略图无法排除微小漏标。

长边归一到 640 后按整数像素框短边小于 48 筛出 10 个目标，均已查看放大区域。117 较模糊，保留待二审。136 至 139 是相似装置背景帧，均在训练侧。现有非空标签均为单框。

另看四张暂留照片原图及 640×480 画幅。仅为 [patricklm35 的 CC0 照片](https://www.inaturalist.org/photos/747009561) 提出两框，按可见足端与身体分别圈定，上下个体足部交叠。仅对应 camera_sha256 68674a1885ce9f9dc711be83edd45ac28eac39fd2326d56b222a7636623eb3eb。已看回绘 .codex-tmp/bugs-r1/pair.png，SHA256 483407c6495fe7102b7e0ba0c983cd734ffb09398aee43d4dfc79f396b24ed3a。两框坐标回读通过，临时副本删除第二框和改错类别均被拒绝。

721594329 左侧虫体难辨，755548764 下缘截断，748296106 同名源图出现在历史 frozen-input.json 文件清单，尚未确认用途，三张保持隔离。新双框仅为待审提案，未分集、未修改 652 包。需进一步核对全库作者分组、近似图及独立二审，未训练、未做真机验证。

## SHA256

- Tools/audit_bugs_scope.py  3f0c14412062a8f285df3307cbfe39d6633043825735492f9ca2cfc70ced8d4d
- Reports/bugs-scope-20261218/audit.json  972d260526b88084c7f70e16553d30932c6892b1973267b3613be469984c1116
- Reports/bugs-scope-20261218/inat-photo-747009561.proposed.txt  e07196c6197fc0ed7b88b38fa3e744da19d2df0af352d12395fc92fb8c9071ac
