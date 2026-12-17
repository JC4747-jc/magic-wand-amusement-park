# 宠物与餐桌遮挡标注候选

父提交 903ece3bd01a004d8eb2bfb01a6a6ab7276ea89a。逐张查看 25 张 Commons 照片，选用 11 张，6 张宠物有 7 猫 6 犬，5 张餐厅有 24 把椅子和 5 张餐桌。优先纳入相互遮挡、暗处、截断、只露椅背等情况。照片页面、作者、许可、像素尺寸、哈希和 xyxy 坐标逐张见清单。未采用的照片不作负例。187101696、9737605 等与现有作者分组重合。首轮 49976823 与 commons-49976877 的作者别名冲突，剔除后重查。

本地运行 python Tools/prepare_pet_room_occlusion.py。依赖本地原图、Commons 元数据缓存、旧开发归档和查重工具。沿用六套归档类别顺序，核对坐标往返、图像方向、许可与署名。含历史候选在内共 33096 对比对，无新增冲突，新图最小感知哈希距离 12。封存集仅作防泄漏比对，94 条旧记录只对元数据。压缩包 CRC、旧开发文件逐字节比对和新增标签一致性均通过。密集餐桌的椅背和桌腿边界仍需独立二审。

本地 .codex-tmp/yolo-training/pet-room-occlusion-dev-20261218.zip SHA256 1ef457d54680c731b96cc2dd3481f883aa39e5d70e6e0ec3bf1c543d8b9bca35。宠物训练 104 验证 16，家具训练 68 验证 25。发布包只含新增标签、清单、类别表、脚本及报告，不含照片。未覆盖正式集，未训练，未验证真机或模型改善。

## SHA256

- Tools/prepare_pet_room_occlusion.py  cc6db3714a65a6808ac0c5556164a9e13115c8ede41ecf230c31389de1216600
- TrainingData/pet-room-occlusion-20261218.json  5cfd7ca63d8fe21f08e3685631b86643093832ceab1e3ee374cfe3a3c3975978
- Reports/pet-room-occlusion-20261218/labels.zip  7696f625adc566644896d70e01e5488c5a8016c51d08c53956e7eda9ec9b850e
- Reports/pet-room-occlusion-20261218/audit.json  24bf6dc3d0c2720f6a18e211c10d0b974f97464814bda7e840882249d5385ef5
