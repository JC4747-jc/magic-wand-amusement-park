# 盆栽数据增量

2026-12-17。使用 Open Images 官方标注与照片元数据定向选取 31 张新照片，来源作者、图像 ID 和原始 MD5 与已登记候选隔离。相似盆景、插花、无花盆或裁切的照片保持 HOLD。使用来源相机图像复核植株与整个花盆的可见边界。

- 3 张符合完整盆栽标注，1 张开发训练候选、2 张来源测试集候选，28 张 HOLD。后者保留审核原因，不生成负例标签。
- 3 张源图均为 CC BY 2.0，保留原图字节、作者、原始照片页、授权和标签 SHA256。增量提供 YOLO 类别 0 `PottedPlant`。
- 现有三张历史盆栽标注保持不变。新数据仍缺独立开发验证组，因此先作为标注增量保存，尚未批准训练。

## 产物

- [数据包](reviewed-potted-increment.zip) 含 3 张原图、YOLO 标签、授权及审核记录。SHA256 `3e509449d3679ad6a112aa3fa86963fb5bb3346589416d1b23e3cb88b6233953`。
- [来源与标注清单](../../TrainingData/potted-context-20261217.json)，SHA256 `837f4dd418956ecdef400bf124f7a2f8706592d6045d46b517b3debba55965c8`。
- 本机审核图 `review-1-1.jpg` 至 `review-3-2.jpg` 与原始候选目录 `.codex-tmp/yolo-training/potted-context-20261217`、`potted-context-20261217-b`、`potted-context-20261217-c` 用于重查；避免传播未入库照片。
- 官方数据来源 [Open Images V7](https://storage.googleapis.com/openimages/web/download_v7.html)。各张照片实际授权与来源见 ZIP 归属文件。

需补采普通租住房间内的完整盆栽、独立开发验证组及 PICO 环境真值。未启动 YOLO 训练或部署。
