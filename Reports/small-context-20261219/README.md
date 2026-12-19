# 贴边盆栽来源核查与远景小目标补标

2026-12-19 15:05 +08。父提交 073915869e7af471bdc05e8858ac7d0f61daf979，本地基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。开发候选，未并入 721 页，未训练或部署。

## 旧候选

基于 [六场景覆盖](../six-win-compare-seat-20261219-1/README.md) 的同一口径，检查复核页中 split 不属于 train、valid 的 147 条记录。仅使用框、图片哈希、来源别名及用途，无预测筛选。贴边指距原图边界不超过 1 像素。16 条盆栽中 3 条局部标注、3 条有 train 角色。另有 plant/held-10191718 与 room/occlusion-10192288 署名相同，后者为候选且带 train 角色，保守按组隔离。并无证据表明它已经参加训练。余下 9 条整图候选待复核，同图 f7e5307116d5c3a7 必须与家具保持一组。pool.json 记录逐图理由，不能将这些已见样本纳入独立盲测。按长边 640、短边严格小于 32 像素统计，旧候选的宠物、虫类及树均未命中。

## 新采集

Open Images 公开 test 分区仅用作本项目开发候选，CC BY 2.0。选用照片作者、许可及页面在 binding.json 中。单路 20 次请求，成功取得 11 图 4543877 字节，和前 832 图及批内按来源别名、哈希与近似签名排重。已查看全部原图和本机 .codex-tmp/yolo-training/small-context-20261219/preview.jpg。宣传页、重叠雪橇犬、模糊剪影与截断树冠 4 图暂缓，不生成负样本。

重新按原图可见范围标注 7 图 10 框，含蜘蛛 1、猫 2、狗 6、树 1。仅土路远犬 30 像素、雪坡树 25.625 像素满足小目标标准。蜘蛛含足端 32.5 像素，仍需补充更小实例。逐图说明在 note 字段。尚需独立复核，不能证明预训练独立性。

运行 python Tools/check_context_pool.py 重算旧候选。首次采集使用 python Tools/collect_small_context.py --fetch。已冻结目录省略 --fetch 做离线复查，screen.json SHA256 为 5fd40b280ee15b571a088df41629ddc00c526e134c184e4a0c65f49456a25cdd。运行 python Tools/label_small_context.py 复查 ZIP 清单、类别、框数和 YOLO 坐标往返。未上传原图。

## SHA256

- Tools/check_context_pool.py  f794eda385fd68afd78f63d8618345ba7d33ce09245c2ea4409f7b5267006d2b
- Tools/collect_small_context.py  5065db586b4cb6bf397e59155ebfcbbc7e1300df14c3a43a64ebabbbbab57fa4
- Tools/label_small_context.py  cdebe11bc54b6beb05c7ea88fa6b432524955060b43986d2fac6fa9744bfbaf6
- Reports/small-context-20261219/binding.json  63404e184aa599916fb5f1c20aaa6847e436da622526ce69b69b21c80d810ca6
- Reports/small-context-20261219/checks.json  7c9dde51fab3bf85be838d6f1702483afbb5d318bc9526f6aa7514c4ffce889a
- Reports/small-context-20261219/labels.zip  9a58393c4dcb64872d85facd23ae81280bdda46eaf05872285707d430273f308
- Reports/small-context-20261219/pool.json  35aab6b53379e1a3deab478466ff3dfef3b8fb37dfc10acc2d1b32cbd531621d
