# 沙发补采与 18 图开发检查集

2026-12-19 18:41 +08，工作基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 mr/jc 0c0b94c9891c749c80cbba65e21c2780692d3ddc。

Tools/sofa_detail.py --fetch 使用已有 Wikimedia Commons 分类和许可元数据，下载间隔三秒，每张限 800000 字节，12 张共 519260 字节。开始本轮时可用内存约 7.5 GiB，C/D 约 135/345 GiB。照片与回绘只在本机，未独立核权。Tools/label_sofa_detail.py 对照开发训练 7620 对、验证 1152 对、整树增量 144 对、青铜兽增量 84 对、批内 66 对，无相同字节、像素或近似命中。110 盲审只核对来源信息与摘要。不同作者仍可能拍到同一物件。

查看 12 张原图和 8 张回绘。131581484 上层长沙发和下层两把单人椅分标。53325357 连续转角沙发按一件，低茶几不计餐桌。198848151 包含背景办公椅，68925543 计入右边局部椅，后者及 36647819 暗部需复核。4 张因边界或类别问题暂缓。回绘 .codex-tmp/yolo-training/sofa-detail-20261219/review.jpg，SHA256 804bd2687b03e74c9223bb6b1813e762aff6e726607286de285004936082763f。

Tools/detail_bundle.py 将三批 31 图的 18 张入选照片索引和 YOLO 标签打入 detail18-labels.zip，未包含图片。index.json 哈希 c1228a1351fddde66ad485146f2c7c27bcf915dc59b74b33905ad59df2b954de。local 相对于 .codex-tmp/yolo-training。逐图解码，核对文件、类别与像素框往返、压缩包回读，共 7 整树、4 青铜兽、8 沙发、4 椅子。13 张暂缓无标签，不能视作负例。仅用于独立于原目录的开发检查，未进入训练、原验证或盲测，不能证明泛化或设备效果。

## SHA256

- Tools/sofa_detail.py  f992d745f13193379a81c4d71350a96fba8411d55028d4eaa9c57c79c54ba978
- Tools/label_sofa_detail.py  74551b01592a614681554794483080217ae3b0fc1d5ab3de53151471265eaca6
- Tools/detail_bundle.py  8de2e5043a085710885b5bf47b7019660b05db6a19cd8a919d1142360a7b9ba0
- Reports/sofa-detail-20261219/binding.json  0111c87817cae4ae165dd39e9ada6adaf22e64eb018888ada57dccf402d0fb5f
- Reports/sofa-detail-20261219/detail18-labels.zip  3d1746e6eafdfbab398fc607a0476f8c2d54c85f5fea9463b1818e1f15e4ee4c
- Reports/sofa-detail-20261219/labels/room/commons-36647819.txt  3b8dbf8838c74ced75a80032da90e64c596656b58ccc010964bb54cfcf79317a
- Reports/sofa-detail-20261219/labels/room/commons-53325357.txt  d31c93b6b38d4ca0177902b08c8e9c4ee460a620f8a4b38a1ab372ab10b3bc0d
- Reports/sofa-detail-20261219/labels/room/commons-68925543.txt  6a01e20fa2cb98fced287ee95086dd18f5d923b78e7b608f48de26df859139c7
- Reports/sofa-detail-20261219/labels/room/commons-79485214.txt  b1c36c612bd2c2d4ed4db75a721eafe9d383674f203b3025482a7bf3d64a6612
- Reports/sofa-detail-20261219/labels/room/commons-97856261.txt  18ece6c30b103741c67d0f86e3d4575159ff65be2f6d701c319cb6f3fb257bd2
- Reports/sofa-detail-20261219/labels/room/commons-131581484.txt  013590901855a73252e3400f7dc2d4cecb39bead88205bf82bb7a2198b7431ad
- Reports/sofa-detail-20261219/labels/room/commons-168615958.txt  6f7a78e4fc700ed132af7b7dd8b0b1bbb947d908ebeb20a3fb9c055eefef87ce
- Reports/sofa-detail-20261219/labels/room/commons-198848151.txt  623ab0f19e7a00bf6c7029afd41aa8121e65d53f079ad79e873402019ea9570a
