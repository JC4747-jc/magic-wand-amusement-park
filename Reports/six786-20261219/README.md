# 非火机六套开发候选及采集查重

2026-12-19 21:45 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，发布父提交 7e559a55d2b4d98ed9d1e0713db4d6720e24ad68。各输入摘要见 manifest.json 的 inputs。

|类别组|训练条数|训练空标|训练框|验证条数|验证空标|验证框|
|---|---:|---:|---:|---:|---:|---:|
|虫类|245|50|203|16|1|15|
|猫狗|108|18|118|16|2|28|
|盆栽|62|16|92|11|1|15|
|家具|96|3|277|25|2|52|
|雕像|119|21|133|20|2|18|
|整树|60|13|49|8|2|7|

旧731条剔除虫类同作者训练图一条，加入虫类34条和树及雕像22条。共690训练及96开发验证，782张不同图，盆栽与家具同侧共用4张。六套分别读标，不混合类别编号。原图和标签留在本地，datasets/six786-4d90599fa4e2 保存18个路径清单和配置。

运行 Tools/audit_picf_groups.py --dev786 指向 datasets 根目录。查重覆盖786条有效记录、1条剔除、63条诊断和近期20条暂缓，未覆盖更早的45条暂缓。与 picf828 的17对提示按无序键对比较无增减。盲审只核元数据。

设置 PICF_DEV786 为同一根目录后运行 Tools/test_audit_picf_groups.py Checks.test_combined -v 通过。重建记录及18文件摘要核对通过。模拟提交命中有效、剔除、暂缓原图及重新编码的镜像。未进行新训练、独立验收或设备验证。

## SHA256

- Tools/six786.py  fd0b0c133466e018f79cf9ecef6ac6361540d98e373bb1bb44955e3ee3ce8ae7
- Tools/audit_picf_groups.py  a251dd9ffe4e51c3a7551c5b8e82a8b016a87f0089e721d86d37751a12041820
- Tools/test_audit_picf_groups.py  b288bd8386b1abd9ac6b7de1aef43de86443c41715b443e6b84f6e01f5c3841b
- Reports/six786-20261219/manifest.json  916bb7a1ae44ab7f3f1f6962a43a8be7fa81589f9bad78739c721082bb5ac946
- Reports/six786-20261219/scan.json  62f6033b75063bd69229c9e9ba12d8711d20d48ac85f8ed91ec14cc1f0f4bfb9
