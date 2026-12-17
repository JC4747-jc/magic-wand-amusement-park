# 家具开发候选 · 相邻床架与餐椅遮挡

2026-12-18 07:22 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，发布父提交 885a756f5b2f799df490e2a31f6b8f873dfa3ae0。仅提交清单、工具与证据，媒体及打包文件留在本机。

从已有 Wikimedia Commons API 记录补采 10 张 500 像素宽的上下铺照片，取 5 张，与缓存的 4 张不同来源照片组成增量。TrainingData 清单逐张记录作者、来源、许可、下载地址、摘要与像素框。每张都按 chair、couch、bed、dining table 四类检查，新增椅 17、床 10、餐桌 3、沙发 0。床架上下层按一组，27204149 中央共用床台按一张。已看原图和 .codex-tmp/yolo-training/room-bunks-review 下全部 9 张回绘，复核时重点看 7535533 花束后的椅背、167659989 远端木椅与 54711391 透明椅腿。边界有遮挡估计，尚无独立复核。

1. 运行 Tools/prepare_room_bunks.py，核对原始元数据和 R2 分组，测试 90 及历史 94 只使用元数据。与 650 张开发图、7 张诊断图和新增图之间共 5949 对，未命中来源或像素冲突，含镜像最小感知哈希距离 14，不保证识别出所有同场景。归一化往返像素一致。增量 room-bunks-20261218.zip SHA256 3c2b3a225dc2dda3b1e9c6abe87a6ca7219938417f2770e2b533d24de956a693。
2. 运行 Tools/assemble_room_bunks.py，生成 .codex-tmp/yolo-training/room-dev-bunks-20261218.zip，SHA256 560c8ef1d34cf60ffbd7b03bd08e103016d20d25c906928a11be70b046e46818。逐件核对 205 项，原家具 93 对与 data.yaml 字节不变，新增 9 对仅入训练候选。共 77 张训练候选 189 框、25 张验证 52 框。诊断集未并入。未训练、未部署，不能推断识别改善。

## SHA256

- Tools/prepare_room_bunks.py  7aa29030aef87e94348af9eaec7735af46aaa4606e33694a54b4767121d1512e
- Tools/assemble_room_bunks.py  9a1832d462419fe5cfcff4fd882f98e5df6c94b0053b2abb1ab7e55627549b23
- TrainingData/room-bunks-20261218.json  9caa78225ef1e9c201ab04fae3012f03431ef0036e735db937f41728c6b178c0
- Reports/room-bunks-20261218/check.json  bab188b4750b998db687a07568eabb95d7648860e6ba83cc7535a000e393010e
- Reports/room-bunks-20261218/assembled.json  8fed08388071732bb79ad23b320e4b1227b768db13e3efba1684836dfdaa020c
