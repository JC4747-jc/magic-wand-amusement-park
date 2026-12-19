# 虫类同源隔离后的开发训练

2026-12-19 20:05 +08。基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 345f2952bd662f06e96fa25b52ff4d8f30843e2c。训练脚本依据原 train_six_transfer.py（ffbe8768e1d1f4a8fba13235b29b74c79b94da0294787a4921579f047a042a93）固定为虫类文件列表，守护器沿用 train_six_transfer_bounded.ps1，单任务。与 [加载器记录](../six-win-val-bugs-source-20261219-r1/report.json) 核对两侧实际成员，逐项核对图像、标注文件及框值。开发训练 211 张、验证 16 张，排除训练侧同源照片。使用原始通用 YOLOv8n 起点。无独立测试推理。

首次一轮试跑 bugs-win-source-smoke-20261219-r1 退出 1。验证按长宽比重排图片与内存标注，文件名数组保留原序。已按图片身份匹配，要求路径集合无余项，并验证每个原始框。修正后 r2 完成 53 次优化，正式开发实验 20 轮完成 1060 次优化，参数变化、加载成员及双份最佳权重摘要均已核对。训练用时 80.65 秒，工作进程采样最低可用 RAM 5.238 GiB、空闲显存 4264 MiB。仅采样。

第 17 轮训练内开发验证 mAP50–95 最高 0.62253，同轮 mAP50 为 0.93662。验证集很小且用于选权，不能当独立成绩，也未与旧模型同条件逐图复测。保留现有部署。最佳权重在本机 .codex-tmp/yolo-training/artifacts/bugs-win-source-20261219-r1/best.pt，SHA256 005097ff9bbf0657600b7f936a879d851b6fb9c7145e95c005d2f7f619dc8bbe。未上传权重或照片。

python Tools/check_bugs_fit.py 复核记录，追加 --local 可核对本机权重。复现训练使用 D 盘既有环境执行 Tools/launch_bugs_source.py 获取有界启动脚本，再在 PowerShell 7 使用新 -RunId bugs-win-source-日期-序号 及 -Experiment bugs-source-smoke 或 bugs-source。旧验证报告和历史训练入口未改。

## SHA256

- Tools/train_bugs_source.py  3f93076cf736515c2d5d3242a22324ff32173360d6cb5cc8d35db5207b508658
- Tools/launch_bugs_source.py  b2cb7db0fbb5c9ba0b58926d8ae5eb593e8ee9c9745ad4ac7e97bf0e015c3cb4
- Tools/check_bugs_fit.py  f898bd908a61435b25ea3df18b0e1de05a5012a4156f844215f19fd199b578bb
- Reports/bugs-win-source-smoke-20261219-r2/report.json  19acbec51163e0ca3d97e9ae85446eed15d57e9e7c9c36fa671ca64d476ae567
- Reports/bugs-win-source-smoke-20261219-r2/resources.json  99add2ad406ad552ce8495b4cc65d566454b407a9b9e95ea7a318bec9d904164
- Reports/bugs-win-source-smoke-20261219-r2/preflight.json  e1e3a990f9a667e9f7a81c26e64de44ad6c4fd5643149b8ae1ad7de310ce182a
- Reports/bugs-win-source-20261219-r1/report.json  f1fb821e3d6e213f269cf508fd3afc0eafe3f8cd990ba92059bd4b5d5364e9b7
- Reports/bugs-win-source-20261219-r1/resources.json  961bb61776dc76f3fa84a31a619b340dcd779df71f82a129bbc8f6485bf605c3
- Reports/bugs-win-source-20261219-r1/preflight.json  ae87c635cf1aa1615c8ee6691eb585ae566b905884f50148f79332fe9d4ce8a2
