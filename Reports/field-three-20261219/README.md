# 蜘蛛、整树与餐桌候选标注

2026-12-19 17:24 +08。工作区 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 de7dcdb46f5dbb8ab0127580de325cf64471f283。沿用其 Tools/bronze_field.py（SHA256 fd4aa5fa9f765a33774c0bc5ca47a6a61ca5301e38f07b7fc68ba8d6a590a799）检查来源、隔离摘要并限制下载。未改725条开发数据、验证侧、92隔离或生产模型。

从已有 Wikimedia Commons 分类与照片元数据中筛选，抓取前可用内存约7.85 GiB，C、D盘分别约135和345 GiB。串行获取18张实拍缩略图共1127016字节，每张上限800000字节。初批第8项52169827返回429，未重试。其余初批请求仍执行。补取4张餐厅照片时将间隔改为3秒并增加429停止。作者、照片页、许可字段、类别、下载地址、哈希和每张暂缓原因见[清单](binding.json)。未在线重新核权。原图和回绘仅留本机。

|范围|入选照片|目标框|暂缓照片|
|---|---:|---:|---:|
|蜘蛛|3|3|2|
|整树|3|3|1|
|桌椅|2|餐桌2、椅4|7|

看过18张原图、3张局部放大和8张回绘。蜘蛛含可见足端，42107212排除右侧投影。整树覆盖树冠到树干落地处，含远景与架空线遮挡。168319738餐桌旁三把椅子分别标注，15923286左侧小椅单列。断腿特写、满幅截断、密集遮挡、座位类型不清及人物占主导等10张没有生成标签，不能当负样本。

按项目每套类别顺序生成 YOLO 标签，逐文件反算像素误差小于0.000021。原757条加室内9条去重762图，再加青铜兽7图。与这769图和本批前序图做原向及镜像感知指纹对比，最小距离10，阈值≤7。92隔离仅核元数据和摘要。对入选8图的来源页和 SHA256 在本批以外 TrainingData 与 Reports 可检索 JSON 中查找，无精确匹配。不同视角同一实景仍需复核。

## 本地复核

用项目 Python 依次运行 Tools/field_three.py、Tools/label_field_three.py、Tools/review_field_three.py，首次缺图才为首个脚本加 --fetch。在 .codex-tmp/yolo-training/field-three-20261219/review.html 复核，末个脚本可接收导出 JSON。Edge 逐张核对 SVG 来源、500像素解码宽度、框数、导出空记录与版本摘要通过，无页面异常。无独立回执，未分组、未训练、未作独立验证。

本机 review.html SHA256 23b47cf5c85b0380675822da68f44c89d0b33e55be83f530d02755956035104a，review.jpg SHA256 10630127af1b61bf83c256fa0086c5876fc506ba69620fa7d553746e39e5997a。

## SHA256

- Tools/field_three.py  bdd4944149bec513b75e9a821a18a35a2cab60e3c21b75322c8811ece71b96a9
- Tools/label_field_three.py  e3223d4f31d3b6e25224f958af373e7cca69a9900a65919e99868e3153a6d7cf
- Tools/review_field_three.py  2f11ca0dba0512082a7b36043142f9695898409646cfc02ab526dfe79a08790e
- Reports/field-three-20261219/binding.json  8e4b669c30ff05e0ac01010f0e328acd6710ee379b3784294c2151b6eb7e0408
- Reports/field-three-20261219/labels/bugs/commons-116117323.txt  57198f38dfb880ad5e9a23b9b2e2d8cf3b487199af02d726c1ddcd87b37e0378
- Reports/field-three-20261219/labels/bugs/commons-26688897.txt  abfd98f5931bdce2bd985058d714395ba3311edb72ab714aa25303ce6cfecf5b
- Reports/field-three-20261219/labels/bugs/commons-42107212.txt  73e3c90fb91c0d6fd21607c5af351384e6ca1560609f40b395f1830274b2cc25
- Reports/field-three-20261219/labels/room/commons-15923286.txt  ee7ceef73a43f9059564426791cc80e38bfc4d6d48fa5efbe06ca62a2b37b5ba
- Reports/field-three-20261219/labels/room/commons-168319738.txt  db47a0591e38210989752f44c4f3727f5709eac1d46df54f80d9772709e313ec
- Reports/field-three-20261219/labels/tree/commons-53699276.txt  78dd888fe34c611ee1e2680cae7815f9e2d4c5cfa3350a0decc3a923e29032a2
- Reports/field-three-20261219/labels/tree/commons-55141116.txt  00a11ce24da007c1a61e2790307ebaa6f56a66c33411c8bcc4af356da967d949
- Reports/field-three-20261219/labels/tree/commons-8344138.txt  bafcf3e2d6ce7e108ed86ad5c82b2f37c6995db683fa3afbe2454472c49ed9c8
