# 遮挡和相邻办公椅补充标注

2026-12-19 18:51 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 37ac22d8946336a2804c248bce39adefd0a5f5eb。针对上次四组配置漏检的遮挡办公椅。只交付开发候选、来源信息和脚本，不含图片、模型。

Commons API 的 Office chairs 分类 54 项，读取 48 个 JPEG 的 imageinfo（500 像素宽、extmetadata），筛去来源冲突或许可不符等项。12 张共 747412 字节。作者、许可、原页、缩图链接及哈希逐图见 binding。复跑需要本地 .codex-tmp/yolo-training/office-20261219 下已固定的 Office chairs.json、meta-1.json 及既有开发档案。office_collect.py --fetch 按序取缺图，label_office.py 离线校验和生成。

逐张检查原图与 9 张标注叠图，19 把椅子。按可见范围标注，办公和会议桌不计作餐桌。160011846 会议桌后五椅与 18635120 五椅重叠，重点复核脚轮归属。97810425 人体遮挡及小目标、114444894 货架遮挡。70751657 床架出画、130370387 后排数量不明、50742891 边缘残片待定，三张均不作负例。

19 框像素边界与 YOLO 标签反算通过。12 图对 731 条开发记录、31 张前批补图及本批内部共 9210 对指纹检查未命中。110 张盲审只比对登记来源和哈希，未检查其像素近似。尚未独立复核、分集、训练或部署。叠图本地 review.jpg SHA256 7e9014bf67ddb72a1c411c1ec2a335270f99f492e70aff2a80946991455df6f5。

## SHA256

- Tools/office_collect.py  2ec2aaf803155449e191ba9ac68c7ec56be4edc6b3e6ea49e3fba37d97e57ab9
- Tools/label_office.py  c9c541656eed43097099f8c294fb14d296fcf467aa5a818495ec9f3e78b5481e
- Reports/office-20261219/binding.json  21f29a6903d48435e2a4b3a75794693178c9c653d0d327632028f67d8b8f7945
- Reports/office-20261219/labels/room/commons-104844844.txt  3417409134d7d3aeb197cb24c787d824d9ed4dc206585ba11bcd42d2e338a4cb
- Reports/office-20261219/labels/room/commons-114444894.txt  a00d5c907f4bd87246b5d83c8af8e473f0ed46d6ebe378248c11c4954514533b
- Reports/office-20261219/labels/room/commons-131078835.txt  13cea99b5e3a5699179c406867addbb224145ea6dd9799da00355d30f5937b8a
- Reports/office-20261219/labels/room/commons-153507119.txt  78ed3af4ad549d8fd26e4f533fd898ada2651309961159480197cd54d7d61e72
- Reports/office-20261219/labels/room/commons-160011846.txt  165ac1eb8c9d739179e271dffa977b3e30b74d2afc5540b468a95901c4f70575
- Reports/office-20261219/labels/room/commons-18635120.txt  6bd9d0b59a0d54da24af97f40e001180d7d882e4f62f12f1fd57c733ff6363c7
- Reports/office-20261219/labels/room/commons-204321811.txt  f415a0dc052704b816286bf0de8956d957cd72c3949a936a891d7c7d936fed9a
- Reports/office-20261219/labels/room/commons-3464162.txt  9b8ec591cc267e99f503445976a089bb7383baf538cdb055dda6f66a5bb434f2
- Reports/office-20261219/labels/room/commons-97810425.txt  50b1f486e2a4e3398ade921276b9689f301e52a1e33e8d1e3177815d61d6d700
