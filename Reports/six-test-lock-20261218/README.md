# 六套数据的测试集冻结与开发包隔离

基于 mr/jc 84b71d13a6040667142bf1442d4377af863b3747，输入 [六套清单](../six-active-20261218/index.json) 对应 .codex-tmp/yolo-training/six-active-20261218.zip，SHA256 a4b6d1704b3bf7779f08f54641cd4791a825d7e8d57fb42c59e457e44709dd7e。

锁定测试图 90 张，含 11 张背景，137 框。虫类 15、宠物 16、盆栽 11、家具 21、雕像 19、整树 8。各类别仅 6 至 31 框，不能据此认定性能充分。test.json 含逐图来源清单、页面、作者、许可、分组、类别和图签哈希。训练及调参不使用测试图片。更正测试标签需另行版本化并记录原因，不能直接刷新旧锁。

按顺序在项目根目录执行以下三个脚本，使用已有 Python、NumPy、Pillow 环境。

1. python Tools/lock_six_test_20261218.py 核对原始清单与图签、组键、像素和水平镜像。对 90 张测试图与 576 张开发图及测试集内部共 55845 对进行 63 位 DCT 感知哈希比对，有可用 content_rect 和匹配 camera_sha256 的图先去留边。距离不超过 7 的唯一一对 commons-38693428 与 inat-404185081 实看图像，背景纹理及虫体朝向不同，按两文件 SHA256 和距离 6 限定例外。94 张另行隔离的旧记录仅比对索引标识、哈希和组键。未来增量包可作为参数运行，新增来源批次须有对应清单。
2. python Tools/check_six_test_lock_20261218.py 基准通过。内存修改图像、标签、训练样本来源组、镜像混入、删除记录、错配来源、迁移分组均被拒绝。原始文件未改动。
3. python Tools/export_six_dev_20261218.py 本地生成 .codex-tmp/yolo-training/six-dev-20261218.zip，67384687 字节，SHA256 7aaffa9e2d80b43926dea3e2dce4c82fb723a2075805c1199bb61c1dedd3acaa。仅 480 张训练、96 张验证、对应标签和六份相对路径 YAML，无测试路径。1158 项逐项回读及 CRC 通过。仅限本机和原始署名资料配套使用，未在远端分发此压缩包。

本次只冻结已有公开照片的测试版本，未证明预训练模型从未见过这些图，也无法排除遗漏的同一地点、作者别名、重裁剪。未独立二审、未完成 PICO 采集或真机验证、未启动训练。现场数据应按采集会话另建独立评估版本。

## SHA256

- Tools/lock_six_test_20261218.py  ecf23d0b501f51a58c0631b9d76e699e8ba8843fe76aeb9aa4bf54694f7d6bda
- Tools/check_six_test_lock_20261218.py  6495fe5bf372643d90cbfba19253b541030c93d00cc682b98def1eac933e49cc
- Tools/export_six_dev_20261218.py  c9997d57b48a16c219cce8a5ef78165984f84422d30409a2a47fe51641552d7d
- Reports/six-test-lock-20261218/test.json  69b4bdbef29eeb62f759198e234a93f6e4bba2eaa1e387122b87ac224208e41a
