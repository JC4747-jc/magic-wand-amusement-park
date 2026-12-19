# 环境实拍与复核

2026-12-19 15:46 +08。基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，mr/jc 父提交 bf006d7d7f9dee9d59ea307cdabbcf6ff6b44004。仅发布初标、来源、工具和分组。未训练，未独立验收。

GBIF 美洲大蠊缓存筛出 109 条候选。iNaturalist v1 后三组请求超时，改用 v2 精简字段。核对物种、research 状态、媒体编号、逐图 CC0、观察者 ID、署名与感知距离。实际查看 64 张缩略图，选看 10 张大图与 preview.jpg。8 张 8 框，另两张足影不清，隔离且不作负例。含纸盒折边、白色竖框、反光地砖和路面，不能全部归为室内。按可辨足部标框，排除长触角。长边 640 时短边最小 51.875，未补入小于 32 的目标。标签 ZIP 目录、类型和坐标回算通过。

本机 .codex-tmp/yolo-training/roach-distance-20261219/all-screen.json SHA256 675d624235e8f309ee8f377f836c367ebfa59d52551bcd0816ba55989cb2c8dc。保留已有本机查询及图片缓存后，依次用 Python 运行 collect_roach_distance.py、select_roach_distance.py、label_roach_distance.py、review_distance.py（均在 Tools 下，不带网络参数）。筛选离线重放一致。后续用 review_distance.reserved_sources 排重 884 张大图并保留 64 个缩略图来源，guard_split 继承历史划分限制。照片与查询原始响应未上传。

本机 .codex-tmp/yolo-training/six-review-distance-757.html SHA256 90a8b8d1bdfe8aa88da94918abb0053aa263bae9241d25826976f8b5c6f5079f。754 图 757 条 715 组。node Tools/test_review_distance.cjs 在 Edge 下通过，检查原 749 条不变、8 新条与 9 贴边盆栽图尺寸及框、模拟旧记录导入与清空测试存储后恢复、同图任务隔离。查看同目录 distance-review-distance0.png 和 distance-review-distance6.png。旧页真实记录需导出再导入。

## SHA256

- Tools/collect_roach_distance.py  539ac6435a444686551ac5934006e1e3d30f8183a19e060918ee0469c602f350
- Tools/select_roach_distance.py  2e50267f02c6ea2757068bcf9feeb178d31a87cb948e7c781579aca8a0fd7516
- Tools/label_roach_distance.py  0d1ed852530f4fcda89e25ca97840bd10e877a0d90d510b2684bd840fcd8b0e3
- Tools/review_distance.py  7776d772a8b11ba3f97636466758113cc31d25705a9de8f59aa4f545c64c3976
- Tools/test_review_distance.cjs  319a5729761e700ef3453c731020d8ae6adb44a5c40f305908ec887215d98ede
- Reports/roach-distance-20261219/binding.json  740d128d8b535a68fd252e8eabf43408b1a17d4d6bff638659f1946f3214c7b6
- Reports/roach-distance-20261219/checks.json  f0df53abd96ea55c5d04e85a9b479f0d82f0f0eaac7ed661f8bad5de3e661f56
- Reports/roach-distance-20261219/labels.zip  3bfca9befce844cef3176fb362b42eef9d5761b00148fd42c87af644185468bc
- Reports/review-distance-20261219/groups.json  766b04eee0f8ccc8574d786a61402c2441b434e701c7183854fbcabf01eab95f
