# 非火机补采分组与盲审准备

2026-12-19 17:29 +08，工作区 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 7bd64be2a10fd917ce173dde82166a57d1dc03ec。依赖父提交中的 Tools/blind_review.html 与 Tools/check_blind_return.py。未上传照片、修改生产配置、训练或运行模型。

## 复核范围

青铜兽和三类补采共12张17框，青铜兽5、蜘蛛3、整树3、餐桌2、椅子4。分为12个待核来源组，保留原725条开发数据、原92张隔离媒体和各批排除项。四页合计737条733张不同图片。检查本机桌面、下载、yolo-training 和两个新增批次顶层 JSON，未发现匹配四页版本的回执。无参 audit.json 是零回执基线，不能用于认定独立审核通过。

核对图片、标签、分类顺序、元数据和回算坐标，按来源页、署名、摘要、可提取的 Commons、Flickr 和 Panoramio 账号检查关联。105个缓存元数据文件中匹配335个历史页面，新增11张有作者账号线索，168319738 仅有署名。未发现已知冲突。不同账号、同地点异角度、翻铸与预训练来源仍无法排除。pending-labels.zip 仅含12个候选标签和来源类别清单，已逐条回读，禁止当成已获批测试集。

104812612 左侧后椅露出弧形靠背及桌下细腿，桌面和支柱分属另一物体。五倍局部核对后保留两个不同类别的框，IoU 0.7768。局部图 .codex-tmp/yolo-training/104812612-detail.png SHA256 53214a03219ee5a0f8465f7b1691975920e6e3e49d832f383440908dd45e7dbe。

## 本机流程

Tools/field_groups.py 接收四个已有标注页的实际导出路径，按版本合并，另写本地摘要。Tools/field_blind.py 生成独立的 .codex-tmp/yolo-training/field-groups-20261219/review.html，SHA256 4a09d061e26c8a4497caa1e73efe4c4d86693c3fe25fa84eb1a33d91c285beac。未看过候选标注的复核人填写代号、框出全部目标并逐张确认，见过或无法判断时搁置。导出 field-blind-review.json 后用 Tools/field_blind.py 加文件路径验证。旧92张使用原 Tools/check_blind_return.py，勿混用。需按真实回执核实人员独立性、仲裁差异并确认测试组后再评测。

Edge 临时配置逐张解码12张图，拖框、搁置、刷新恢复、导出以及 Python 回读通过。测试仅使用1条模拟有框和11条模拟搁置，未保存为实际回执。空代号、版本错误、缺图、有目标无框、无目标带框、非法框、额外答案字段与额外顶层字段均拒绝。

## SHA256

- Tools/field_groups.py  49a6d439b18f2f62f8c5b0984fdabeb8dbe1d665bf413a7bebdf0e1f33a7bb8f
- Tools/field_blind.py  acb191f0c1033ff6f886fd8d1cfcd361031e61d0e8fad004e348a1337d8ad227
- Reports/field-groups-20261219/audit.json  28b78b28ca3e2e3ac12cf4a07b5a452fc6e79bb972f488bf110c2d71ea115640
- Reports/field-groups-20261219/pending-labels.zip  4683106093bb8c9d1ee9772943a28af6641ce20619e3577f479e96480aa483ef
- Reports/field-groups-20261219/queue.json  ced27880592624053e435e4334bd65d609dfc4d83096eb157fe3a69e1395bbda
