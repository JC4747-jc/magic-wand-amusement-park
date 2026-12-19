# 室内沙发候选标注

2026-12-19 17:56 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 c788eddabcde6d535b2fd62e23450b63fdf7c94e。未改生产模型、725 条开发数据及原有 92 和 12 图独立队列，未训练。

从已有 Wikimedia Commons 分类及图片元数据中筛选，串行取回 13 张实拍缩略图，共 660992 字节。每张上限 800000 字节，抓取前空闲内存约 7.8 GiB，C/D 盘约 135/345 GiB。另有 14843302 读取超时，不再请求。来源署名、照片页、许可字段、元数据摘要与原图哈希见 binding.json。未核定完整权利。照片及回绘保留在本机 .codex-tmp/yolo-training/sofa-field-20261219。

已查看 13 张原图及 6 张入选图的回绘。候选 7 个 couch 框，含三分之二侧视、局部截断、低占比户外及双沙发。32817739 左右座具各一框，中间边几及前方茶几不按餐桌标注。203720771 左侧裁切，98220842 底部裁切，复核时注意可见边界。另 7 张因邻座难辨、人物遮挡或大幅裁切暂缓，逐图原因见 hold，不能用作负例。按开发侧与前序补采共 787 个图像摘要及本批前序图筛查正向和镜像签名，最小距离 14。作者、账号及页面未命中历史筛查，无法保证场地独立。

本地运行 python -B Tools/label_sofa_field.py 再用 python -B Tools/field_blind.py --room-extra 生成无框 review.html。该页 SHA256 97e25d87d8a0daeb62bfcaa59806aea0c1207b43110c42a2b14a02838e8fc15f。逐项验证 6 张内嵌图字节和既有 104 张队列无哈希交集。空文档与缺图回执均拒绝，旧 12 张页面重建哈希不变。真实导出在 --room-extra 后传 room-extra-blind-review.json 路径核验。未收到独立复核，未分配集合，未验证设备。

## SHA256

- Tools/sofa_field.py  5506f6ee72b9671f1eba5eb04510816b11863d66cfec5e3eed91bdd3840be04d
- Tools/label_sofa_field.py  5153ddc2d2e2ba6f9fab00c4910d3d4116fdff7df5a553cd54e3147b58cc560c
- Tools/field_blind.py  e49b1e05f919ae3e8ec2fda6e3c0c122b6ceef3a04a4502f75dac2563eff891d
- Reports/sofa-field-20261219/binding.json  9a935e0a60b64bea0f9b9a6ba48ebfcc7d43a2269df8ddd370a0655dddb6109b
- Reports/sofa-field-20261219/queue.json  263b05585fcd7f2040c06390a4203d490164faa7d36b86eedcc4325bf47390ad
- Reports/sofa-field-20261219/labels/room/commons-107350052.txt  165819a4dfbcbfb0e0499b1a53d678863352a6b271912bd72468c65a917c3787
- Reports/sofa-field-20261219/labels/room/commons-135604686.txt  ee9ccb96171097cc080d028c47d52d6888e8c145c864073a35081c00c2e8744b
- Reports/sofa-field-20261219/labels/room/commons-203720771.txt  18510f7a762fe5d03863c6a1563af15ddebcc725798ccf889b3bda5443334771
- Reports/sofa-field-20261219/labels/room/commons-32817739.txt  7a8d0eed932e907f3534d96a6239a8df1368124cf3ab48bf427484c06f2af3a9
- Reports/sofa-field-20261219/labels/room/commons-5403827.txt  678b97ceb6ccb6cde18383a2a20f62881b4d7bb8a874b94d0c1ec8b72346311d
- Reports/sofa-field-20261219/labels/room/commons-98220842.txt  90dec67f85be823248353b1437c746260fe8988c71b2330c477092e08a199d12
