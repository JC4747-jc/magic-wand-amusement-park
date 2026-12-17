# 六套 YOLO 开发集审计与候选训练

基于 mr/jc 5c4f8743f50e42af95754372b055240a50d77ee5，JC 本地开发基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。只发布检查与训练工具、开发指标和来源摘要。未发布照片、权重或设备验收结论，未改生产服务。暂停打火机。

## 数据边界

[开发包与冻结说明](../six-test-lock-20261218/README.md)中的 90 张测试照片未参与本轮开发。使用本地 .codex-tmp/yolo-training/six-dev-20261218.zip，SHA256 7aaffa9e2d80b43926dea3e2dce4c82fb723a2075805c1199bb61c1dedd3acaa。审核依赖[记录索引](../six-active-20261218/index.json)、TrainingData 批次清单和两张盆栽的原始署名文本。

[审计结果](check.json)核对 480 张训练图和 96 张验证图的图签哈希、类别顺序、框范围、来源分组及镜像。跨集合 46080 对未检出精确冲突。63 位感知哈希距离 ≤7 的两对均为蜘蛛，逐张查看后保留。inat-photo-744462912 为浅墙长足蛛与幼蛛，inat-photo-733186495 为纹理面深色蛛，commons-15772326 为浅背景俯视蛛，足部和躯干形态不同。该检查不能排除未知同源，也不能替代独立标注复核。

## 实验

在隔离环境使用现有通用 COCO yolov8n.pt（f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36），每套独立初始化。虫类先短训 1 轮，91 批并确认参数变化。正式候选每套 20 轮，输入 416，batch 2，AdamW，随机种子 42，禁用 AMP 与联网，单并发。沿用 Windows Job 资源限制，启动需内存空闲 6 GiB、显存空闲 4 GiB，运行期采样低于 3 GiB 或 1 GiB 时触停，C/D 盘分别保留 20/25 GiB。PowerShell 子进程受本机执行策略限制时，改在现有会话直接调用脚本，未改系统策略。

[详细实验记录](fits.json)含各轮指标、版本、每套最佳权重 SHA256、资源采样及日志哈希。各 run_id 对应本地 Reports/<run_id>/ 的 preflight.json、resources.json、stdout.txt、stderr.txt，以及 .codex-tmp/yolo-training/artifacts/<run_id>/ 的 report.json 和训练任务的 best.pt。训练目录为 D:/MagicMRTraining/yolo-cuda-20261118/runs/<run_id>/train。采样值不代表连续峰值。

## 逐类开发结果

单独重载各 best.pt，在同一开发验证集复测。P、R 为验证器按曲线选取的工作点，候选置信下限 0.001，NMS IoU 0.7。未使用生产阈值，不能等同线上召回率。小框以原始输入长边等比缩至 416 后面积小于 32² 估算，未计随机增强。

|类别|训练框|验证框|训练/验证小框|P|R|AP50|AP50–95|
|---|---:|---:|---:|---:|---:|---:|---:|
|Cockroach|63|8|3/0|1.000|0.000|0.105|0.040|
|Spider|77|7|4/0|0.591|0.221|0.311|0.098|
|PottedPlant|31|15|1/5|0.106|0.267|0.114|0.033|
|Tree|36|6|3/0|1.000|0.803|0.942|0.645|
|chair|64|28|5/3|1.000|0.000|0.009|0.003|
|couch|24|9|0/0|0.240|0.212|0.216|0.102|
|bed|24|8|0/0|0.125|0.250|0.160|0.088|
|dining table|18|7|1/0|1.000|0.000|0.054|0.030|
|Cat|59|15|0/0|0.040|0.200|0.092|0.045|
|Dog|39|13|0/0|0.090|0.385|0.084|0.021|
|Statue|36|12|4/2|0.014|0.083|0.028|0.009|
|BronzeBeast|27|6|0/0|0.041|0.333|0.295|0.111|

蟑螂、椅子、餐桌在所选工作点的召回率为零。此处曲线返回的 P=1 不代表有效命中。AP 汇总了多个阈值，因此仍可能大于零。

以重载复测的 batch 2 为准。训练结束时自动验证的批次划分不同，虫类自动验证平均召回约 7.9%，复测约 11.0%，两次皆有大量漏检。六次训练采样中最低空闲内存 5.29 GiB。

盆栽验证集 15 框中 5 框是小目标，训练集 31 框仅 1 框为小目标。建议优先补拍室内远景盆栽、遮挡家具及不同墙地背景的虫类，按房间和采集时段隔离来源，保留现有测试锁。整树只有 6 个验证框。候选均不接入生产，后续需要独立标注复核、与原模型同条件比较、冻结测试和 PICO 实拍。

## 复核入口

在项目根目录使用隔离 Python 运行 Tools/audit_six_dev_20261218.py 可输出检查 JSON。训练依次调用 Tools/train_six_bounded.ps1，参数 -Experiment 对应各训练项的 experiment，-RunId 对应 run_id。已有目录禁止覆盖。Tools/validate_six_bounded.ps1 -RunId six-win-val-20261218 使用这组六个固定训练目录做开发复测。用 Tools/check_six_fits_20261218.py 加复测 run_id 可校验本机证据并输出汇总。开发图和环境需本机已有，仓库内的报告不能独立重建私有缓存。

## SHA256

- Tools/audit_six_dev_20261218.py  5e240517067b8ae7b4874fc058984d61b30e379ca0421258aa80cf7822f91267
- Reports/dev-audit-20261218/check.json  6cb4348ee334915ea74c8c6978dd85bcc0a23fde43fb0659427ec9657ab5af9b
- Tools/windows_statue_training_policy.py  a3b06d96751d7d67b0cabfd0aff141afbc215198fad6b6624fd93cf2150514a0
- Tools/train_six_dev.py  4f56bd41ef31c36da0419ed37d0f19da7fa6335bef6882b62178682883dbdbc4
- Tools/train_six_bounded.ps1  2360f223912b075ba084ba430e354e8e4439649b4461ccfecabe8d603881e257
- Tools/validate_six_dev.py  70de88368dd0e3557bbb6b66d64f3d2bb7bb291f417a1a2062a0784f860a2ae8
- Tools/validate_six_bounded.ps1  30f00dfabb0cc5496f988480c638a736a09481ab3e639a0456ddd0ac4c147a1f
- Tools/check_six_fits_20261218.py  1a7d903e45f1c6f5a7f1123e4b4e2f37f1685d9cfcd27f8a70370fed47aa9600
- Reports/dev-audit-20261218/fits.json  1c3f98755b9f9951cb1648aeec4181a825b090bd98b68b7ebc6e12730f104aea
