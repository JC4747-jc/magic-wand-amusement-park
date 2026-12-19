# 青铜动物增量候选

2026-12-19 18:34 +08。工作基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 mr/jc 736b204f3efcf19cb9bd4363b67caaae3f0eade1。未改变 731 条开发记录或 110 张隔离队列。只交付脚本、来源和候选标注，尚未分集、独立复核、训练或部署。

Tools/bronze_detail.py --fetch 沿用 Commons 分类和元数据缓存，串行间隔三秒，单图上限 800000 字节。7 张缩略图共 595965 字节。作者、分类、照片页、许可字段和哈希见 binding.json，meta 相对于 .codex-tmp/yolo-training/statue-beast-20261217。未独立鉴定实物材质、雕塑或照片权利。拍摄者和来源别名检查不能排除同物异角度。

逐张查看实拍、缓存描述和回绘。158488281 犬包含弯尾和四足，排除黑色底座。122568308 狼的后腿与旁边雕塑边界需复核，材质依据分类。13577587 纪念碑的马和犬分别标注，照片说明明确两座铜像。器物与动物范围不明、群像重叠或混合材质的另外四张暂缓，未生成空标。

Tools/label_bronze_detail.py 核对类别序号 1、坐标和文件摘要。与训练记录 4445 对、开发验证 672 对、整树增量 84 对、本批内部 21 对均未命中相同字节、像素或近似规则。盲审只比对摘要和元数据。回绘在本机 .codex-tmp/yolo-training/bronze-detail-20261219/review.jpg，SHA256 dbd5bfb60f857a4408bc8e491ef6ae777a40debc7cd7fd07247fefd72d524c1c。

## SHA256

- Tools/bronze_detail.py  9badd739c7837b8f031564081d875c9f87508bc5b2b2a2dbc9db614f0a3c4e48
- Tools/label_bronze_detail.py  404acf297de1f5431c0c234bcc29c12050e2ca33daf1d22fbfec216c86d26ef7
- Reports/bronze-detail-20261219/binding.json  8d5e62d10df408c499400af9d36a3597aa146a3fa2872403ff055578da20898a
- Reports/bronze-detail-20261219/labels/statue/commons-158488281.txt  1fd37e4a945b7bee669b84e7d9b77c35117040f1c16fd8e1f19bd0dbba507847
- Reports/bronze-detail-20261219/labels/statue/commons-122568308.txt  48d25ff266d7c8ad06afd386a3f472bfd3c39e53f71104f85c6c2c4852ccba65
- Reports/bronze-detail-20261219/labels/statue/commons-13577587.txt  8d05875cef9ec4e0cd928875121c0dfc926a293ed8161fe02dd07477fa1a1bff
