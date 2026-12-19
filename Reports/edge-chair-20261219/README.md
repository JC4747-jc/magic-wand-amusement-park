# 贴边椅子与完整入镜对照

2026-12-19 19:29 +08，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 60f8fdcb8bebf00109a45f0373c61b78f499c8e6。依据[42 图诊断](../six-win-compare-table9-20261219-1/README.md)的四处共同漏检选取新来源。按相同口径，框占整图至少 4%，距图边 2 像素内计为贴边。

edge_chair.py 使用已校验的 Open Images validation 元数据和 CC BY 2.0 来源。按来源标签预选 16 张，单文件上限 2 MiB。首次 4 张请求失败，改用 sofa_field.download 恢复 3 张。c643263c50a7ad29 读取仍超时，已移出固定列表。15 张共 4786875 字节。原图留在本地，作者、许可、图片链接和哈希见 binding.json。

逐张查看并重标。两张椅子与沙发双标签素材按可辨的单人座各标一把椅子。访谈图 2ddc8a002b4183e1 标出左侧双人沙发和右侧扶手椅。11 张共 12 把椅子、1 张沙发，椅子中 7 个贴边，5 个未贴边。部分场景有人物遮挡，未贴边不保证无遮挡。酒吧座位、拼接座椅、婴儿床、露台桌椅 4 张待判定，没有当负样本。已查看本地 review.jpg，摘要 9d3c9c7b0efd4b63ef937826b4fdd87a0211bc958750eaed78aad77ee3868610。

label_edge_chair.py 对 731 条原开发记录、93 张既有补图和批内执行 12465 对近似检查，无命中。110 张盲审仅核对隔离信息。supplement63.py 校验来源去重、图像哈希、标签坐标回算和压缩包回读。旧包复算哈希不变。八批共 108 张，63 张开发样本含 3 张空对照，合计 101 框，45 张暂缓。仅含标签和索引。训练与验证集未改，未作独立盲审或部署。下一步按原参数比较新增 11 图，分别统计贴边和非贴边椅子。

## SHA256

- Tools/edge_chair.py  10242e46caec8507be99271b52b3082f8a38e44d5acb7bebb9ee6482893b3a5f
- Tools/label_edge_chair.py  3badc31137b3f82927d7bdf4af69044b5b0c857bdde98bcc2bae14d0cf24e53b
- Tools/label_table_pair.py  d0a461ad99df65dcab82f7b23723e281046e910b7dfa9e991bb0dbb43c82ca97
- Tools/supplement52.py  9b8103067257f3aa2a6286ad6b328a2988cdc32468d8ccda8279caea721b78b8
- Tools/supplement63.py  97596baf046b7c052b7f21280468c9d92f67d2d69160e0dc4741e21a0f8e2803
- Reports/edge-chair-20261219/binding.json  3c5511627f9e23ccc052c04d692c1520c2379581c12c76cb0b7d7d3ee9bc4788
- Reports/edge-chair-20261219/supplement63.zip  f6945b7c12db9d6dffc3337a4da115b0d2f8b65e0f157e5468ed1d68cee99152
- Reports/edge-chair-20261219/labels/room/oi-09e617d9d3120b32.txt  a2692c1988607473b6d93f6c52724cdd0d2a61d2687af8144c4324439f6a76ee
- Reports/edge-chair-20261219/labels/room/oi-2ddc8a002b4183e1.txt  05659de5796a2b0bb86a6e9b980fb76cc0d1076ac00e61ab450ce92cbf143e1b
- Reports/edge-chair-20261219/labels/room/oi-450ec03ca23c48ee.txt  4881d31280ba9754abe6d5ff6020e0ecf670dabf7f04fa6f53de777c690104d2
- Reports/edge-chair-20261219/labels/room/oi-48a4f8356d194373.txt  76cb3b8886e8d7229a23444fc7ec13f14299f713346c7febe8e28f6fdd96910a
- Reports/edge-chair-20261219/labels/room/oi-4ad6955cadc6eafa.txt  c13072c7faab2462f9a848c3b02cfafeafab7f2ae43355ec26900a858cea1d6f
- Reports/edge-chair-20261219/labels/room/oi-9676935a510cd518.txt  67498b0bef83431e4454b4bcfddb7dbd308dad933fbfc8a9b23132f4b68a7f01
- Reports/edge-chair-20261219/labels/room/oi-cba9d69e6a1b1687.txt  f5393f66b23a3899e16367da41aa0e891acada4e23e643d93b86afbf8973626c
- Reports/edge-chair-20261219/labels/room/oi-cfbec9a293d2ee73.txt  1bd7b9aa438c2b0d6551f9870d62d4f37489bc16e0510d8369f2fb77afcb0718
- Reports/edge-chair-20261219/labels/room/oi-e3d9a16b0b22bb6f.txt  b6c828be1c0804b18bf2af02eeb26a1e7ee9fe21b0450425fd282a166d9b60d7
- Reports/edge-chair-20261219/labels/room/oi-ee47ccab89a75d0d.txt  b3d481754fdfbd09873eb7a7d5d7c69fd83730141c858a2cdc5cc95068c118db
- Reports/edge-chair-20261219/labels/room/oi-fff50186c03c8474.txt  09b646801b479f21b7c1be2f552b730ab4fa0425b4d1117b60302ac22b2043ca
