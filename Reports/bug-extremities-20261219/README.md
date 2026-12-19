# 蜘蛛原图足端复查

2026-12-19 14:17 +08，mr/jc 父提交 a01ebedbfd246bbf7fb70b1c8f910fae5821e002，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。使用[17 张采集记录](../bug-confusers-20261219/README.md)的零起始序号。查看下载原图 5 张，另对照暂缓图的 640×480 帧。按可见足端估计原图范围，分别按实际补边宽高换算，左上向下取整、右下向上取整。

|采集序号|结论|
|---|---|
|0、8|木板多目标与残肢、木屑蛛网遮挡仍未解决。隔离，不发空标签。|
|5、10|对应回放 4、7。原框四边包含可见范围，余量 0 到 3 像素。保留原框。|
|6|织物背景单蜘蛛，原图范围 [151,75,712,687]，补边后 [209,35,473,323]。上足端模糊，新增一份待复核 YOLO 标签，仅匹配 audit.json 对应 frame 哈希。|

暂缓三图与旧 686 张开发、92 张隔离样本及同批其余 16 张做含镜像的感知哈希比对，最小距离依次为 18、18、16。隔离样本只程序计算。未改训练、验证和测试划分。新增样本无模型回放，未独立验收。

依赖上版本机复核页及图片缓存。项目根目录依次用 Python 执行 Tools/review_bug_extremities.py，用 Node 和 Playwright 执行 Tools/test_bug_extremities.cjs，再用 Python 执行 Tools/check_bug_extremities.py。打开 .codex-tmp/yolo-training/six-review-extremities-701.html 默认显示织物图。先从旧页导出记录，再在新页导入。生成脚本可追加导出文件路径校验。Edge 核对原图解码、坐标、筛选、导出文件名和旧版 700 行，已查看叠框。临时模拟记录合并 701 行并拒绝旧版本越界和错误标签。截图哈希记录本机测试，模拟结果不计验收。

## SHA256

- Tools/review_bug_extremities.py  dd93806b6c1ab40cd5a238bb340c4843c0933ed19d029f8dd77927e511b41220
- Tools/test_bug_extremities.cjs  0492785ce4425fb9facacf055a4fe230651baee572924dcfcd9c2727b3d48b34
- Tools/check_bug_extremities.py  3e96acecaf4a965e2450a89b9ad2ee478882d27cd33b326e78c655db2b48ca21
- Reports/bug-extremities-20261219/audit.json  560687f70626ae9ce8f124d9bce61a3435a1eab82ebb1bd59fbd4ff327ed99bd
- Reports/bug-extremities-20261219/checks.json  b5aee50afede0d6255815ba5f3dd2da55373647e2f72259f4e368aa77a8a355f
- Reports/bug-extremities-20261219/inat-photo-728420970.candidate.txt  dd2693ff2870c9a602ef5e493b6e4b6ded58cf154134ada1a1f519af4676b988
