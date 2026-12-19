# 蟑螂复核与来源划分

2026-12-19 15:36 +08。基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，mr/jc 父提交 3d1ff8789b42b5cf6f81b81049cd6bf6491fb7be。开发复核页共 746 张照片、749 条记录、707 个来源组。新 12 条都是待审，6 张隔离未加入。旧页的实际复核结果需要从旧页导出后再导入。

使用 checks.json 中的 iNaturalist 批量查询和本机 .codex-tmp/roach-observers.json 快照。12 条核对观察编号、物种、research 状态、照片编号与单图 CC0。以账号 ID、登录名及署名补充来源关系。对冻结测试索引只做观察者编号筛查，没有命中这 12 个编号，未打开测试图。不能由此证明不同账号拍摄的一定是不同实物。

- 720927366 与训练记录 bugs/inat-407564596 共享账号，拒绝 valid。
- 615491416 与历史验证记录 bugs/inat-photo-735254588 共享账号，拒绝 train。
- 以后使用 Tools/review_roach.py 的 guard_split 和 reserved_sources。基础分组检查未覆盖历史验证约束。两个反例均被拒绝，同侧模拟分配通过，实际分配仍为 held。

具备本机缓存时运行 python Tools/review_roach.py 和 node Tools/test_review_roach.cjs。页面 .codex-tmp/yolo-training/six-review-roach-749.html SHA256 89c93cc62d364bcc3f968cb89f36a1a4927a180e32e8f98db1f60a4f11538bcd。Edge 实测旧 737 条一致、新 12 条与贴边 9 条图像尺寸和 SVG 框、模拟导出后清空测试存储再导入、同图任务隔离。已看同目录 roach-review-roach4.png 和 roach-review-roach11.png。后者 A1 曾遮住目标，调整后复看并断言文字下沿高于框顶。仅测试复核工具，未独立验收标注，未训练或启动 Unity。

## SHA256

- Tools/review_roach.py  34a7f01b2cc6715298fc4752d785f3d5d9410173e819d430eda8002761c52d0c
- Tools/test_review_roach.cjs  4f4fd1df33a0fc42968a73190ad5f7513fb7f026ceb558d5a14ec5240adb170d
- Reports/review-roach-20261219/groups.json  8de67e1654f84e9e546a05dea2b423376f37bc1b79f82e6023c4ed17ae1ca357
- Reports/review-roach-20261219/checks.json  9958936d1fbb229003f58e8287d1164d21b5e8b012fd42f25b514d7c5c3d6494
