# 盲审回收后的标注比对

基线 mr/jc be544ffbbb5f73f01785057ea795f861316c6d95。供收件人离线使用。盲审提交前不要给标注员查看原标注或差异结果。工具只读，不改数据划分、训练集或审批状态。

在仓库根目录用现有训练虚拟环境执行。第一个命令检查原标注和临时测试样例。第二个命令的参数是回执所在文件夹，可替换为实际目录。

```
python -B Reports/annotation-agreement-7773b5fa/test_agreement.py
python -B Reports/annotation-agreement-7773b5fa/agreement.py Downloads
```

|回执|图数|可比图片|原框数|
|---|---:|---:|---:|
|blind-review.json|92|88|224|
|field-blind-review.json|12|12|17|
|room-extra-blind-review.json|6|6|7|

首批依赖本地 .codex-tmp/yolo-training 下的 six-active-20261218.zip、six-open-intake-20261218 和 Reports 中的锁定清单。标签逐项核对 SHA256。其余两批使用 field-groups-20261219 和 sofa-field-20261219 中的已绑定记录。按图片哈希关联，调用 Tools/check_review_inbox.py 验证整批格式。缺批仍输出已有批次并返回 1，格式错误或原标注摘要不符则报错终止。退出 0 仅表示三份比对完成。

逐图按优先级显示一个结果。hold 留待确认，no_reference 表示没有原标注，count 表示框数不同，class 表示类别构成不同，location 表示同类框无法按 IoU ≥ 0.5 一对一配齐。consistent 包括双方都标为背景。0.5 仅用于筛查，临界框和小目标仍需人工核对。四张预留图没有原标注，即使标为背景也不会自动通过。

本次仅验证原标注读取和三组测试，包括多目标换序、重叠框不能复用、临界值、缺批和错误回执。未收到真实回执，无法证明复核独立性或标注质量。
