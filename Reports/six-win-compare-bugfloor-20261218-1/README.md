# 虫类小目标漏检与标注敏感性复算

2026-12-18 10:37 +08。mr/jc 4bbc78ea2c2d15040c008542ea587e308caa6a1b，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。对照 [0.399 回放](../six-win-compare-bugaudit-20261218-1/README.md)、[三处小目标提案](../small-bug-bounds-20261218/README.md) 和 85 号足部提案。没有训练、改正式标签、改生产配置或访问盲测照片。

原服务及权重不变，临时 SceneRouter 的全局置信度改为 0.05。逐项校验 199 张图的摘要、类别和真值、服务文件、权重、分组，按分数大于 0.399 过滤后与旧报告逐框一致。原始框和离线同类 IoU > 0.5 去重框均按同类 IoU ≥ 0.5 一对一计分。三处小虫及 85 号修订在 8 档的训练总命中、误报和漏检均不变。三处小虫最高分同类框 IoU 分别为 23 号 0.796→0.771，49 号 0.519→0.725，62 号 0.882→0.872。前两张原门槛下没有出框，低门槛分数为 0.3611、0.3979。标注按可见肢体审定，不能按模型分数反推。

下表为去重后命中 / 误报 / 漏检。小图是训练子集，另有未分组双蜘蛛各档均 1 / 0 / 1。43 张负例中仅 1 张属开发验证。

|统一门槛|训练 182|小目标 10|开发验证 16|
|---|---|---|---|
|0.399|131 / 0 / 9|6 / 0 / 4|13 / 0 / 2|
|0.35|134 / 1 / 6|8 / 0 / 2|13 / 0 / 2|
|0.15|137 / 8 / 3|9 / 0 / 1|14 / 2 / 1|
|0.05|139 / 17 / 1|10 / 1 / 0|15 / 7 / 0|

已看 46、113、145 非目标昆虫及 183、188 蜘蛛开发图。46 号置信度 0.3515 误报蟑螂，113、145 在 0.25 误报蜘蛛。188 的错误蟑螂框 0.2629 高于蜘蛛 0.0947。固定蟑螂 0.399、仅蜘蛛 0.15 时，开发验证蜘蛛从 5 / 0 / 2 到 6 / 0 / 1，训练蜘蛛从 70 / 0 / 7 到 75 / 5 / 2。按类仅为离线诊断，维持生产设置。需补充独立长足蜘蛛和易混虫类背景。score.json 和 spider-only.json 的三元组依次为命中、误报、漏检。

本机 Python 运行 Tools/prepare_bug_floor.py，从父提交原字节派生本机临时启动器和工作器。实际使用 Tools/local_bug_floor.ps1 -BugAudit -RunId six-win-compare-bugfloor-20261218-1，已存在同名报告禁止重跑。运行 Tools/check_bug_floor.py 可离线复算。使用旧权重 f020ff44eccaf9ec7076df5c3b0d61279947f0b858ba3667df1d82a6dfb8c890，单进程有界执行，采样最低可用 RAM 5.323 GiB，进程树采样最大 RSS 1264.88 MiB，未触发停止。

## SHA256

- Tools/prepare_bug_floor.py  c7e5893d2c94d48deddc37b3df2b344e3e19d461483e1d6032b3a7140215b552
- Tools/check_bug_floor.py  811f4dd2ccc4ca98b036f5a6b15588673b72c58d4a072b0ef178e204595f5bbc
- Reports/six-win-compare-bugfloor-20261218-1/score.json  1f2112e91d0dbdf8a1a31026ff7ca3339e2d300eed077ebeee6b871472ce26a1
- Reports/six-win-compare-bugfloor-20261218-1/spider-only.json  fc61de74388c8c10cb883219dd4798a22167352a559c172db798991e82cf21e5
- Reports/six-win-compare-bugfloor-20261218-1/comparison.json  a7e3faf790bb24801d034387caa64c9c1cb24f58f1900f72b4c77f53fffc0c93
- Reports/six-win-compare-bugfloor-20261218-1/preflight.json  3c17f57abee85ec6302514a40106bf05b48ffcb8a649248e231a2a62c1c7d4d5
- Reports/six-win-compare-bugfloor-20261218-1/resources.json  d3e30c28f11e43f2fa0c08d3ced1dee498a574398a131722af1aacb44614f6d1
- Reports/six-win-compare-bugfloor-20261218-1/stdout.txt  c43587d212a18c383d766ad7057d7ecb3f9cf64c953b97effa023ef4e44023f0
