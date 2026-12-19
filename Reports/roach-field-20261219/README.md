# 蟑螂实拍初标

2026-12-19 15:31 +08。基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，mr/jc 父提交 63c0af34154fe47a16134ed103eb94a85dd9632c。仅开发候选，未加入 737 条复核页、训练或盲测。原图、缩略图、原始查询与预览留本地。

通过 GBIF 筛选德国小蠊 20 条与美洲大蠊 200 条观察记录。仅保留逐图 CC0、iNaturalist 发布、署名与权利人一致的照片。作者名与观察链接、照片编号、感知距离参与排重。作者显示名无法保证账号唯一，后续入组前仍要核对同人来源。binding.json 保留查询地址与 SHA256、每张初标图的来源和署名，已隔离样本只保留标识、哈希和原因。

逐张查看 7 + 10 + 1 张大图。5 + 6 + 1 张保留虫体与可见足，排除细长触角和投影。6 张隔离，不作背景。含墙缝、置物架、地砖等，也有户外和容器近摄。仅凭画面不能确认室内拍摄地点。缩略图连通域会把地砖缝和虫体合并，人工补查取得 609189861。长边 640 时其框短边 42.5，为本批最小。小于 32 的目标仍为零。若干网络请求超时，未全量下载。后续优先直接看小图选远景，不依赖连通域。

在具备本机缓存的仓库根目录，依次执行 python Tools/collect_germanica.py、python Tools/collect_americana.py、python Tools/collect_americana.py --tile、python Tools/label_roach_field.py。均已离线重放。输入在 .codex-tmp/gbif-{germanica,americana}.json 和 .codex-tmp/yolo-training/{germanica,americana,tile}-20261219。保留采集快照，实时查询变化时不能替代。检查 ZIP 文件清单、类别 0、像素坐标回算、874 图排重及预览哈希。已看 .codex-tmp/yolo-training/roach-field-20261219/preview.jpg。未独立复核，未运行 Unity。

## SHA256

- Tools/collect_germanica.py  3f86ed912f18b0775db476e80b041e8a3df9aacb8f8a5b0d32b97fc04af356dd
- Tools/collect_americana.py  696c34c1e74a325614e7841a3fbe5b3ffe2ca537d5bf55c27d5d5b0725b46cfe
- Tools/label_roach_field.py  a6adc7901d51271857c7ff84f73b77e68fc419c433846f4e52834b5bb18269e3
- Reports/roach-field-20261219/binding.json  3eb5e71b2684c18f14b9821c6baea473b10671ce71a27d4ba6e862734c35a744
- Reports/roach-field-20261219/checks.json  d53f331127dd2b11d0e69f90e7dce50943e96a23eca7806539a1c222cc40a2a9
- Reports/roach-field-20261219/labels.zip  0f58e4e0c89e801830c764268f52e3e4dbbe61ab9a901824fd790582efefb55b
