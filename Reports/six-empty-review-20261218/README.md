# 六套数据的空标签复查

来源 mr/jc 69650d2870a1ebedf43f6e197b82a63e8901a76a。输入 .codex-tmp/yolo-training/six-active-20261218.zip SHA256 a4b6d1704b3bf7779f08f54641cd4791a825d7e8d57fb42c59e457e44709dd7e。

运行 python Tools/review_empty_six_20261218.py，核对标签行数、哈希、测试背景名单，查看 .codex-tmp/empty-review-20261218/1.jpg 至 5.jpg，另看 60、65、75、76、111 原尺寸。decisions.csv 按序号、组、ID、划分和双哈希与归档逐项核对通过。训练 90、验证 10、测试 11，均保留原标签。仅按各自检测类别判断，不能将这些空标签直接用于合并类别训练。

- 虫 44。盲蛛状、衣鱼状、蚰蜒状等与蜘蛛、蟑螂分开。缩略图观察仅说明外观，无法排除微小虫体。
- 宠物 22。60 为犬形摆件，65 为候客区的人和包。盆栽 7，含地栽和瓶花。
- 家具 6。75 右侧有轮推车，76 为带腿收纳箱，均未见明确餐桌或座椅。
- 雕像 25。依据 Reports/statue-field-train-20261121/README.md 和 TrainingData/statue-profile-split-v4.json，97 为木雕犬，80–84、99–104 为陶瓷类，沿用动物材质区分。树 7，111 为开花绿篱。

未发现需改标的明确漏标。本次为知晓原标签的目检，未独立盲审，未变更测试集、训练或验证设备。未发布照片。

## SHA256

- Tools/review_empty_six_20261218.py  41acd4bb6552b5a6aa5d5327dc72c69cfdf3f495b8f590501f2c6df39458fbb8
- Reports/six-empty-review-20261218/decisions.csv  42d209581436558f333e7c6548aaea89acbdda28136c211ad87a2dd85749a568
