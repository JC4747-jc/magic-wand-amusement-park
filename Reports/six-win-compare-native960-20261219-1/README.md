# 同源清晰度与推理尺寸的分离检查

2026-12-19 19:00 +08。工作基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 df21e6db5d16811651f5d519399ed5f75995ab4d。只看 4 个已知困难场景的 16 个候选框，含同一候客区 12 把椅子。没有新增独立样本。

使用 lounge_native.py --fetch 复用一张已缓存候客区图，新增三个同源 Commons 960 像素宽版本。见 [尺寸与哈希](../lounge-20261219/native960.json)，原页、作者和许可见 [来源](../lounge-20261219/binding.json)。由原 500 宽标签按横纵比例分别换算、四舍五入。compare_six_bounded.ps1 -Seats17 -Seats960 -NativeSeats 在新 RunId 运行。四套权重和原评分规则不变。check_native_seats.py 核对同图、同权重的 3 组记录，输出 paired.json，每组依次为命中、误报、漏检。

|模型|500 宽输入，640 推理|500 宽输入，960 推理|960 宽输入，960 推理|
|---|---|---|---|
|原配置|3/4/13|2/2/14|2/3/14|
|716|4/5/12|2/2/14|3/6/13|
|indoor|4/6/12|4/3/12|4/4/12|
|dining|4/3/12|5/5/11|4/5/12|

已看 15 组错误叠图，见本地 artifacts/six-win-compare-native960-20261219-1/review.png。960 推理下两种源图的候客区命中均依次为 1、2、2、3，未触及 8 目标上限。高清木框红沙发全被判床。弧形红沙发原配置无返回，三候选误报餐桌。高清前后双沙发仅 indoor 同时正确命中。单靠清晰度无法解决这些样本的类别混淆，暂保留原配置。后续针对木框沙发、床、茶几和转角座椅补充可区分类别的开发样本，复核前不提升为正式标签。

本轮两次有界任务均退出 0，采样最低可用内存 5.807 GiB，进程树采样最高 801.46 MiB。脚本复核历史运行需要对应提交。未读取盲审像素、改生产配置、训练或验证真机。

## SHA256

- Tools/lounge_native.py  57459abb3d34e7636a370d55faff1d651ac8553cd6d393a8890e617ae47e3c40
- Tools/detail_probe.py  ba4a836750266e422b2fd98ed18809010af70bf41c47b012cefb97af63109504
- Tools/compare_six_bounded.ps1  8c6a7d62bd2a4b9a4b6ab0fad2c353ae28b669ea6494dfd1c5250724ba1078d1
- Tools/check_native_seats.py  7876d7b196d99aab14a82ba9e9709640749ffa550d589409be850b7af171c625
- Reports/lounge-20261219/native960.json  6c1e2490e7844641b302b8fd1c3b3ec4fff4a0fefc632937bab7035a8881ef8a
- Reports/six-win-compare-native960-20261219-1/comparison.json  42aa071b7e4c8fa10c5469a25e85c84cae197bf789095d07750e4fbaf665aefc
- Reports/six-win-compare-native960-20261219-1/resources.json  90e08f795eac4cd45f24dd0926c66d5896b152b7d7f00124776a39fead15add3
- Reports/six-win-compare-native960-20261219-1/preflight.json  7086770bd825a2e09884649841678b2c5414e4aa602257bb1e3ed361496058e5
- Reports/six-win-compare-native960-20261219-1/audit.json  29e5abd2507c8a84c30ac0a2924116904e8b850a3d6fa2ddd0c49fb3a0e0a7fc
- Reports/six-win-compare-native960-20261219-1/paired.json  04383412a93da1ee279c5fd3044bc951156601fc8219e2cfa48e2968e8e4a05b
