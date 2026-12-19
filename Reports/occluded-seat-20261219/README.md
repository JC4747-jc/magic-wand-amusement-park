# 遮挡座椅与裁边盆栽补标

2026-12-19 14:51 +08。父提交 b84983457cf2f93c672ce6f155e8a45a074caf37，本地基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。仅作开发候选。未加入训练或独立验证，未修改生产参数。

来自 Open Images validation 的 CC BY 2.0 照片，binding.json 按选用图片记录作者、原页、许可和像素框，来源框仅用于筛选。按来源、图像哈希、近似签名与既有 818 图及本批排重。17 次请求，成功取得 14 图共 3841987 字节。全部原图及本地 boxes.jpg 已查看。逐图决定见 note。未标的 8 图不作负样本，其中包括无可辨容器的枝叶、镜像及座面重叠场景。原图留在本机。

6 图共 8 条标签记录，10 把椅子、1 张餐桌、7 盆植物。厨房和双工位办公室各有两套标签，同一 key 必须分在同一组。办公桌排除在餐桌类之外。重点复核屏幕后仅露靠背的椅子、交叠扶手、厨房远处竹子及左侧出画的叶尖。未获独立验收。

使用 python Tools/collect_occluded_seat.py --fetch 单路采集，已冻结的本地目录不重复下载。运行 python Tools/label_occluded_seat.py 离线重建筛选清单并核对 SHA256，检查 ZIP 成员、类别、像素范围和 YOLO 归一化往返坐标。screen.json SHA256 为 ac99b85e9df60a981fb88e756e592be981dbbe8c51a2b6000d31c8a339238d25。

## SHA256

- Tools/collect_occluded_seat.py  4dd4d95e4bc6f8a1f2d1d3f5bb1b68b2ec8f230866857959cfaf732926261388
- Tools/label_occluded_seat.py  a136e58262afa4c9fb8094086d3da045a98b07368cf9f64ed1fcf5950108305a
- Reports/occluded-seat-20261219/binding.json  f9106062256a48c21c205ab2d1c436b63ae2731cf415aa407ba2c79673aced29
- Reports/occluded-seat-20261219/checks.json  b3af49529b7e66b043a6b7ad5bddf59c3547eb657343ce65c7e29c1e5244a9a9
- Reports/occluded-seat-20261219/labels.zip  0c83902ecb9ab7ae5144a961ca3840c4cb8906203638054d9152bab7512d7be3
