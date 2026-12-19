# 餐桌与茶几开发样本

2026-12-19 19:18 +08，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 84b8036fe147f7d5de622ca9edee5aa0e12574f4。

先用 audit_table_groups.py 核对原验证集 25 图与此前补充 33 图。825 对交叉比较未检出同组或近似图。保留原划分，补充图仅作开发诊断。

table_pair.py 从 Open Images 验证分区筛选素材，原始来源、作者和许可见 binding.json。专门餐桌分类未找到可用新图，扩展到桌、茶几、餐具和椅子。下载超时后用备用请求方式恢复两张，bb6f263c768b4459 延长超时仍失败，已排除。原图仅本地缓存。

label_table_pair.py 检查 21 张，与 731 条开发记录、72 张旧补图及批内共比较 17073 对，未命中近似图。110 张盲审仅核对隔离信息。查看原图及本地 review.jpg（SHA256 0f529d17c23ccdb4005483a96344610f34d77b99a09d35d32f94059cef5806bd），复看办公椅及宴席遮挡。7 图含椅子 11 框、沙发 2 框、餐桌 2 框。会议桌和办公桌不标餐桌。低茶几、窄边桌各一张作空标签对照。其余 12 张待判定，无标签。

supplement52.py 从七批绑定重建补充索引，核对图像哈希、类别、坐标回算和压缩包回读。93 张中 52 张可作开发对照，共 88 框，含 3 张空标签，41 张暂缓。压缩包只含索引和标签。未授权入训，未做独立验收，未更换权重。下一步用原配置与候选在新增 9 图上对比。

## SHA256

- Tools/table_pair.py  b218b984c6367b5bbe1366f40e24ab626160fa1e2d2586312a73f1507ad06038
- Tools/audit_table_groups.py  38c34bf3cc4f0c60246926a8c4f68012eb144c8dd5e427823c13c60fa27444d3
- Tools/label_table_pair.py  9942374f60656e2cf37c90d052d281ee16cc9c70d68689e1482fec40a3ddf405
- Tools/supplement52.py  fdea8c10e583a0af6eb49b17cdec0a0434b5711c21d995c039665de73956dd8a
- Reports/table-pair-20261219/groups.json  5bfc39f4f40f6158f74be2e8d31ec5fa3865b647733a91d9b41a3ade3b398ebe
- Reports/table-pair-20261219/binding.json  24146f981f0b4242215d313c0bed04ae2ab7437e470f73322b4c404d880d88bc
- Reports/table-pair-20261219/labels/room/oi-238450f5d97b2d2b.txt  e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
- Reports/table-pair-20261219/labels/room/oi-4e8a3deb19536f31.txt  4d01a52b9b2fb859052af6b338f3406925f2a9eddcb50ebb82de094b06cd5109
- Reports/table-pair-20261219/labels/room/oi-5a883350d0ae01a3.txt  ad72b36db3f0cd233696e94c43a156866f614d96fb455a41cb498a170405042b
- Reports/table-pair-20261219/labels/room/oi-78b957aaaef79d41.txt  704bfc1866799257c322865066b547233eeccb906067c08849b4aedd4d2c3585
- Reports/table-pair-20261219/labels/room/oi-8d0b1e22cc02c96a.txt  b624d3ad92709bf8a53895cac01c380ca04cdf49cf713ddea18795805a3021ea
- Reports/table-pair-20261219/labels/room/oi-96cf8b51e360e98e.txt  e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
- Reports/table-pair-20261219/labels/room/oi-d2fd5a5b75deb8e6.txt  9d0934575e305d84454fad300187b99fd7747fb84d6e7ce7b2429a041e2d2ce3
- Reports/table-pair-20261219/labels/room/oi-d9ee0aa080c3f5a1.txt  0328d103422169ade6ad978a87cac07f765f738ea169d397f2c5479252d01312
- Reports/table-pair-20261219/labels/room/oi-ee248bd9c09cba0c.txt  858181894016ba5bdf9dd59667a573f5d9e47daa281d79dfe20dd5d295f3bb8e
- Reports/table-pair-20261219/supplement52.zip  fa754ecd1343b44c70ce3d7d905390a1bc1e1bb9610099d17a158f6c3139f650
