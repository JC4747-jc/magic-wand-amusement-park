# 虫类三版同图复测

2026-12-19 20:10 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 4e44b903027e64351c706d2936f27e6049b4f26a。使用 [211 张训练候选](../bugs-win-source-20261219-r1/README.md) 与前两版最佳权重。16 张开发验证图包含 8 个蟑螂框、7 个蜘蛛框和 1 张非目标图，独立盲审 110 张未参与推理。三版初始化来源与训练参数相同。两版历史批量复测均值、逐图矩阵与 [旧报告](../bugs-716-results-20261219/comparison.json) 一致。

|版本与报告键|批量 mAP50|批量 mAP50–95|路由蟑螂命中|路由蜘蛛命中|路由误检 / 漏检|离线去重后误检 / 漏检|
|---|---:|---:|---:|---:|---:|---:|
|早期迁移 prior|0.9395|0.5553|8/8|5/7|2 / 2|0 / 2|
|716 candidate|0.9351|0.6149|6/8|6/7|6 / 3|4 / 3|
|同源隔离 isolated|0.9495|0.6097|8/8|6/7|3 / 1|2 / 1|

批量评估以 640 像素、batch 2、置信度起点 0.001、NMS IoU 0.7 计算 AP。矩阵按预测行、真值列，阈值 0.399，匹配 IoU 0.5。训练内第 17 轮 mAP50 和 mAP50–95 各为 0.93662 和 0.62253，均为训练记录最高值。上表使用重新加载权重的独立运行，勿混用数值。

逐图部分复用项目 SceneRouter，以本地临时配置指向三份权重，640 像素、置信度 0.399、NMS IoU 0.7、最多 8 框，按同类 IoU ≥ 0.5 一对一匹配。错类会同时计入误检和漏检。与批量矩阵分别计数。离线复用 scene_protocol.suppress_overlaps 计算同类 IoU > 0.5 抑制结果，未启用生产去重。验证图无多目标同框，无法判断相邻实例被抑制的风险。

## 隔离版逐图错误

已实际查看以下三张开发原图并对照报告框。其余 13 张按程序核对。

- commons-63872375 白色窗框旁一只蜘蛛，路由无检测。该图与已排除的训练样本来自同一摄影账号。
- inat-photo-710617067 衣鱼属于当前两类之外的非目标，路由同时报蜘蛛 0.727 和蟑螂 0.644。同类去重无法解决。
- inat-photo-767115733 一只蜘蛛，路由给出 0.822 和 0.422 两框。离线去重保留高分框。批量矩阵中此图未重复。

隔离版比 716 少 3 个路由误检和 2 个漏检，批量 mAP50–95 低约 0.0052。比早期版多命中 1 个目标，也多 1 个误检。开发图参与过选权，样本有限，不能归因于单张训练图或据此切换生产权重。下一批优先补白底蜘蛛、衣鱼等非目标和多实例近邻实拍。未验证相机、立体定位、手势、Android 或 PICO。

## 证据

python Tools/check_sourcebugs_comparison.py six-win-val-sourcebugs-20261219-r1 复算逐图计数与去重，附加 --local 核验三份本机训练报告及权重。历史报告缺 trainingReport 字段，已按原始报告字节核验，716 的归档另按 JSON 内容核对。路由输入 SHA256 见 report.json，已与交付父提交比对。旧脚本与配置保持不变。复现时在现有环境以 Tools/launch_bugs_comparison.py 生成受限启动脚本，PowerShell 7 传入新 -RunId six-win-val-sourcebugs-日期-序号 与 -Compare716 bugs。用时 6.99 秒，工作进程采样最低可用 RAM 6.02 GiB，外层采样最大进程树 1341.81 MiB。

## SHA256

- Tools/compare_bugs_source.py  405b2384022c7f7b102cf8d4773ed44da71c449b1cbec9b92f60a07039aacb36
- Tools/launch_bugs_comparison.py  3c07c600f2fac2f18daf7a4be53c7c3a4900034139191a8fa9655dd588c907f3
- Tools/check_sourcebugs_comparison.py  b621186af193a003b8b5cffd03d8655ed406f85c98b6f9b88a6346d35c0992a2
- Reports/six-win-val-sourcebugs-20261219-r1/report.json  975405c7a9afc6edec67e2eee21101fb7ed8c61c6f7124fa3fbdcb51c7b1edb0
- Reports/six-win-val-sourcebugs-20261219-r1/scores.json  cd3a25f7775ed92b74722dfbfd0a7131cdb825236e3d79e2c1423ce208c7c4ab
- Reports/six-win-val-sourcebugs-20261219-r1/resources.json  2ebee79eaa059c88ca54317a2c937242bf3512b9c17748542ab4bc96bd9d5fcb
- Reports/six-win-val-sourcebugs-20261219-r1/preflight.json  d05a1cd5b5cb964e6939cbf21333cf8e6b78b8f6d362640cabdcd33ca56fa230
