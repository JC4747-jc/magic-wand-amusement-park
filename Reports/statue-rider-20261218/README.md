# 骑乘雕塑训练候选 · 2026-12-18

来源提交 cdfa52f3adcb6ef26aa730dd0d27022cdb0b95c3。Wikimedia Commons 14 张实拍逐图检查，排除历史保留作者、无马主体、截断背影、多组小雕像各 1 张。10 张各标骑手 Statue 与马 BronzeBeast，按可见轮廓框，排除底座。材质不作鉴定。作者、原页、缩略图、许可、尺寸与哈希见清单。

Tools/check_statue_rider.py 校验来源元数据、像素框及 YOLO 往返，连同既有 12 张诊断候选执行 14883 对比较，另查 94 条历史元数据。唯一冲突为旧 geo-5453542 和 geo-7189737 同源，诊断样本均未进入训练候选。相似度筛查不能排除所有同景情况。

本地 .codex-tmp/yolo-training/statue-rider-dev-20261218.zip 为独立开发候选，89 张训练图，原 20 张验证图不变，SHA256 11ef694782357765c96d7a25651d37df9f72771cea35c46cfb7dc36065af6e6b。远端仅含检查工具、清单、报告和标签，复跑依赖本地目录、原始元数据及既有归档。未独立二审、未训练、未部署、未验 PICO，原 666 图与冻结划分未变。

## SHA256

- Tools/check_statue_rider.py  e94a6f2b22e742d3939f05bf676642ae5fc1f7a4fc73b727585c2340e2f9736a
- TrainingData/statue-rider-20261218.json  8cccfe215f1cb086325e7f10964009b015333bad1ed9eed4e69e50cbecb621d0
- Reports/statue-rider-20261218/audit.json  db7b15fc135ecd207e4cf5e885d711dcf664ce5c5c6c4ce72656cbd946f3dafc
- Reports/statue-rider-20261218/labels.zip  a4c3fd14ce5a43cef7e65f5c920b1f1240445ee052a46230cf6f6ae33e0cf31d
