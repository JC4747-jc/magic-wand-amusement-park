# 六套开发数据实读与餐椅框修订

2026-12-19 18:26 +08。工作基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 mr/jc ec5a17eb529d86d6ac353e0d0d4167153f31a83e。只交付开发候选、加载工具和证据。没有训练、独立复核或部署。

## 影像核对

参见 [来源与原标注](../chair-back-20261219/README.md)。同源 1280 像素宽图仅用于复看，合计 840573 字节，下载上限各 1200000。训练候选仍为原 500 像素宽缩略图。查看两张高清图和 .codex-tmp/yolo-training/chair-back-20261219/revised.png 回绘。102126742 左下木框无法确定实例，保留三椅一桌，记录复核疑点。113884609 修订五个椅框，包含右前椅的坐垫、后方木椅扶手及左侧露出的椅背。左侧贴近衣袖的细边不另计一把。保留原始标签和全部旧划分。新版标签见 labels，图像摘要及坐标见 manifest.json。

## 本机重放

1. 复用原 716、室内新增 9 条、餐桌新增 4 条与上批文件。仓库根目录运行 python -B Tools/chair_review.py。缺少高清缓存时可加 --fetch。复用本机 D:/MagicMRTraining/yolo-cuda-20261118/datasets 下的原目录，只增加 chair-extra-r1 两张图及标签。上传内容不含照片。
2. 运行 Tools/validate_six_bounded.ps1 -DatasetOnly -Portable -Expanded -RunId six-win-val-expanded-20261219-1。复跑使用新编号。原 -Portable 不带 -Expanded 仍指向 725。portable-731 与四个数据目录并列，加载器也以空目录测试了带空格路径。
3. python -B Tools/check_chair_split.py six-win-val-expanded-20261219-1 对照本次加载回执和四份清单。loader.json 为原始回执，复跑需另存新报告，避免覆盖。

## 结果

实读训练 635 条 810 框、开发验证 96 条 135 框。共 727 个不同图像摘要，盆栽和家具共用 4 张。图像摘要、去任务前缀的来源键及既有组标识均无跨集冲突，无法排除未登记的同物异角度。110 张盲审仍隔离。逐类数量、空标数见 loader.json。

Ultralytics 8.4.212 离线读取，核对路径、张量尺寸、框数、类别、空标及读前读后哈希。进程退出 0，6.95 秒，可用内存采样最低 6.877 GiB，进程树最高采样 642.44 MiB。

## SHA256

- Tools/chair_review.py  3777c7e80777774432effe6a18de5ca54f7c61dd6f66f4ff2077993412604747
- Tools/check_chair_split.py  d9d13c4440e5f8fc105f5a675b51a52654b8e85417bc33e1cf4d32c1dd3f32b3
- Tools/load_six_candidates.py  74f22b7197f927d06b6b5da1a5e1737fcbe6c78aa3250936b1576dc91fbad532
- Tools/validate_six_bounded.ps1  8b64564dff2b54fdbf513610a4378dadfc73dbc7adb45ccac2d5a21ba598df4c
- Reports/chair-review-20261219/manifest.json  b1ead4999fb4a842bf801a31f3f8f2b1d9e2b3810441268d9a0f4d2538404673
- Reports/chair-review-20261219/loader.json  c92213903fd2247511ccb5e85608d9a3b0f75b6e471ae826dc51e5c453a2e7ab
- Reports/chair-review-20261219/split.json  4fd60adb9b8f780edd880f5e51af96b7738520874170d5bb5adec9d6574da5cf
- Reports/chair-review-20261219/labels/commons-102126742.txt  5d9a66e07dfd5c59186573b7dc32e1fd6002d08f4014d362f36080e50e35341f
- Reports/chair-review-20261219/labels/commons-113884609.txt  cede207f0bdd8e2c7d121f95a51b75532099e993d321aecea13f21f8d6abf86a
- Reports/chair-review-20261219/portable-731/bugs.yaml  88c2b19c824193986fa7f47b1bd7615d3a5e45283a7c52c0e6140ea7e9f89717
- Reports/chair-review-20261219/portable-731/pet.yaml  978bcd8be3ef04d7e08fe06248dd2b0f7bbcf422033ad60ae419f47ceef622bf
- Reports/chair-review-20261219/portable-731/plant.yaml  8c775cbe5ea9fd44d2e7914251223b5ba16c92f1eee46d1e82bec847e54894bb
- Reports/chair-review-20261219/portable-731/room.yaml  782f696dc6793f7964efcdc5f04b292fb9613f97eeb7994df31ff6304a8f5b26
- Reports/chair-review-20261219/portable-731/statue.yaml  6478aa1da0c6968cfdae00ee562ac50fce4635991c89b66372c4aab4096949d4
- Reports/chair-review-20261219/portable-731/tree.yaml  e75b9f88df6f9a18bedaa03eeeb73167f5ad56cdde917902964fd13fbe65143f
- Reports/six-win-val-expanded-20261219-1/resources.json  fdf246076fe823619afa725b982cc6bbb91a803320af7a3ec780d65ff8675052
