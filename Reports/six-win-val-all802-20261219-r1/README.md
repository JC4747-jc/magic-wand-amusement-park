# 六套开发候选扩至802条

2026-12-19 22:03 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 0f213f87e7c5ab9bc6dbe248ab34f40ba0a76e41。输入见[候选清单](../six802-20261219/manifest.json)。本地目录为 D:/MagicMRTraining/yolo-cuda-20261118/datasets/six802-7b7568701072。

原786条保持不变。新增铜兽8张8框和卧室8张13框，仅进入训练候选。其余8张继续隔离。24张与历史915条、盲审110条元数据及批内来源标识无已知冲突。未读盲审图。六份验证清单逐字节一致。总计训练706条893框，开发验证96条135框，798张不同图片。

|本轮实读|训练条数|验证条数|核对框数|
|---|---:|---:|---:|
|家具|104|25|342|
|雕像与铜兽|127|20|159|

Tools/six802.py 生成清单。Tools/validate_all802.py 派生受限启动器，以 -DatasetOnly 单线程离线检查。Tools/check_all802.py six-win-val-all802-20261219-r1 核对通过。276条501框原始和640补边坐标一致。其余四套复用[上次实读](../six-win-val-all786-20261219-r1/README.md)。旧雕像 EXIF 警告仍存在。外层运行6.87秒，采样最低空闲内存6.759 GiB，未触发停止。

Tools/audit_picf_groups.py --dev802 指向 datasets 根目录，覆盖802条有效和137条诊断、剔除及暂缓记录。设置 PICF_DEV802 后运行 Tools/test_audit_picf_groups.py Checks.test_extended -v，通过两张模拟重复提交和互斥参数检查，原17对相似提示无变化。加入采集查重入口后重建清单摘要一致。图像与账号筛查无法证明不同实物。未训练、独立验收或真机验证。

## SHA256

- Tools/six802.py  43ea7c8890853d97cbebe80d629874712f1c937eb1d72117f54edc90884aa13b
- Tools/load_all802.py  d54b27d730c8c2180d3b3774471c7d2f759d39c619d0d2587687835cf7271683
- Tools/check_all802.py  e6aba0e8a57dc18a13c565e26db6dc45c40e07192da3ae0df1275e241ca934e3
- Tools/validate_all802.py  0ca6d99bad806144fc1099394f8f9a75f60c7d8c416773955c06f38de3dfa9e8
- Tools/audit_picf_groups.py  b184be01d8643660932d4643880196f573262c00298d83691d7f8cfe206faa52
- Tools/test_audit_picf_groups.py  40b9142ec30f1b281dfa2f6d34036a478678aa8085ca72a40a54bbf565030990
- Reports/six802-20261219/manifest.json  7f41556a89b323eedeb0da4606689d82d4a8540a8ac1804d99359d596d92b588
- Reports/six-win-val-all802-20261219-r1/preflight.json  2a3d139d31950236b2e30b7a82004c7d1f0042b7a8ca6fed098ef45e8eb8eaa4
- Reports/six-win-val-all802-20261219-r1/resources.json  3955cc4ce17e1a9f84b1c394c8e90875decc14f606418285f0c0b7108b10273d
- Reports/six-win-val-all802-20261219-r1/report.json  d78e1a2d66bd362104de3b5a636b4ba469a999c079408af2aa6b3a90aee40c29
