# 增加四张餐椅照片后的开发对照

2026-12-19 18:10 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 ce4dd2a23960087eebcd44f0c512cf94425197fe。复看 76004379 后方高椅与 26837806 两把靠墙黄椅，可见部分与候选框相符，按原标签试验。尚无独立复核。未读取 110 张盲审图，未切换生产配置。

Tools/dining_fit.py 仅在 D 盘 datasets/dining-3520883efcf4 新增四张图片、四份标签和相对路径配置，引用原有两棵开发数据目录。Tools/train_six_transfer_bounded.ps1 的 room-dining-smoke 和 room-dining 依次执行一轮、二十轮。加载家具 94 训练图（椅167、沙发30、床34、餐桌35）和原25验证图。参数与 [90 图训练](../indoor-fit-20261219/README.md) 相同，460 批增至 480 批。候选权重仅在本机 .codex-tmp/yolo-training/artifacts/room-win-dining-fit-20261219-1/best.pt。三次任务依次耗时 9.12、44.62、4.66 秒，退出码均为 0，外层最低可用内存采样 5.642 GiB。

Tools/compare_six_bounded.ps1 -RoomScale -DiningFit 通过临时 SceneRouter 配置复测，640、置信度 0.399、NMS 0.7、上限 8、同类 IoU ≥ 0.5。所有图片哈希、标注、服务和评分脚本一致，逐帧复算两版统计。复测需新 RunId，代码中的对照权重固定取上述运行。

|命中 / 误报 / 漏检|原候选|四图增样|
|---|---|---|
|全部|37 / 10 / 15|35 / 7 / 17|
|椅子|15 / 6 / 13|15 / 5 / 13|
|沙发|9 / 2 / 0|7 / 1 / 2|
|床|7 / 2 / 1|7 / 1 / 1|
|餐桌|6 / 0 / 1|6 / 0 / 1|

已查看统计变化的 10 帧。20066529 左前椅和 79056416 单椅找回，76375327 桌后两把窄椅丢失。20062642 红沙发误报床，13736393 漏沙发但找回床。暂不替换。后续针对仅露椅背、单椅和双人沙发的混淆核对训练覆盖。对照图在 .codex-tmp/yolo-training/artifacts/six-win-compare-dining-20261219-1/difference.png，粉为原候选，绿为增样，SHA256 a35770b682365a3b705efee5e5ec25d7c89871e9d20e48d2e2120d092b59f3b8。无独立评测、Unity 或真机验收。

## SHA256

- Tools/dining_fit.py  315eb055595dcc5b9b2cfde9692a7e7580724abe5015e8a27c97514df1b97e2a
- Tools/train_six_transfer.py  ffbe8768e1d1f4a8fba13235b29b74c79b94da0294787a4921579f047a042a93
- Tools/train_six_transfer_bounded.ps1  80ba5749b5f4b48a7eb9aa0821e82b423986f51b298c519a8a06bac28096e367
- Tools/room_scale_dev.py  f2f6db5b26880b092a50568e537b0eca4e49d89e5bc8793556ae931894365a82
- Tools/compare_six_bounded.ps1  7e0da1a96a00a21062f673f95c2760186bbfc5208cfb05b44fb567879d20fa05
- Reports/dining-fit-20261219/manifest.json  ea75e3b3970cf4354389db50e98a49d9e3795949a5fd33d11e4d876158f931b6
- Reports/dining-fit-20261219/smoke.json  f40487668f209b468ac29eebbe9468832360eaaf8b8e1f163383abcdf656ddec
- Reports/dining-fit-20261219/fit.json  d4ca44a6f6b27f73b8966d27ef5977209cfd3c10f191d270d5c4c7bbaa39dd46
- Reports/dining-fit-20261219/comparison.json  8649891190fcca335de13cd18826fe3bce0a2367286066f272d09aced7ba6354
- Reports/room-win-dining-smoke-20261219-1/resources.json  141aa91d2ff3a10f902185b9b5690a1b7e604dace9b0d43cc6747c436fa21f68
- Reports/room-win-dining-fit-20261219-1/resources.json  e3ed1ad12678330c4a0d57ba8e90132229a29d3fb13234b697396e199401d84f
- Reports/six-win-compare-dining-20261219-1/resources.json  d815da0deeda7d0f0865e373fd57a48ff692452818143f4eca0b010a08190a23
