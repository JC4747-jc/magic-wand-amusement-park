# 出租屋糖果雨避让天鹅

2026-12-21，父提交 a543997c28b3868644192345f235cc08d397b6fb。使用[连续手势对照](../room-continuity-20261221/README.md)同一虚拟回放，1862 项输入仅 ParkActor.cs 不同。正常播放和撤销恢复时，按主相机到每颗糖的射线投到湖景局部坐标，根据两只天鹅的范围和展开程度平滑缩小糖果。下落轨迹、时序和水母保持原样。

![上排修改前，下排修改后，从左到右为施法前、初段、中段、后段](comparison.png)

主天鹅区域用粉、黄、青色筛选作遮挡指示，四帧从 7、7、206、516 变为 7、7、7、7。7 是施法前底色计数。右侧后段 1266→1283，雨仍可见。小天鹅区域两轮均为零。人工查看上述对照与[四效拼图](room.png)。复核此前 TCP 分层图，正面、偏转 35° 和 52° 水母与湖面重叠 0、2855、2922 像素，天鹅所在行均为 0。这三组旧图只检查水母。

Unity BridgeRoutes v1 虚拟手势 28 项通过，停发后状态清除，隔离工程还原 1840 项。采样最低可用内存 4.12 GiB。未测打火机、现场 YOLO、PICO 双眼视差或连续走动，前一版 APK 不含此修改。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  d6570fe3b41f1c1072ae25daec2172d557935896c5894d14e476380e7a02d198
- Reports/room-swan-clear-20261221/casts.tsv  0a2eeb93db4d6d546f593f4a9a2a62181541826175181ef33303fdd32e783298
- Reports/room-swan-clear-20261221/comparison.png  f68e43430dc8728d4ffbb400b7a730509b6c490564b8c7ce022834a6c5bc5283
- Reports/room-swan-clear-20261221/continuity.tsv  67a61f289ac80425adfc4c73319938bff0979c6373e062b22b7ad8fe2d941b26
- Reports/room-swan-clear-20261221/evidence.json  487e6414b656efcd82b3fb7ed53c68913a65eb0bdf631a897ab86115ca08aa00
- Reports/room-swan-clear-20261221/result.txt  023dd68919d00ae63db08cd2a0a91bd6a49f6801676e057956a2f5372738b2a4
- Reports/room-swan-clear-20261221/room.png  fafb4cd932fc0428865fb5ff0476a6c0a157aa293feca12620fbe1b1f9f449df
- Reports/room-swan-clear-20261221/routes.cs.txt  758163c3315b1b4781341cde8404b92040e4ef74238088a88cb245c691ee50f2
- Reports/room-swan-clear-20261221/routes.meta.txt  4528948a77650453f106222c8c871746f315bd594c90cc80ee881314957251b3
- Reports/room-swan-clear-20261221/routes.txt  d624384e5c68a061f4827d203f18f3c72f5b38f895f63eec9a62640468623c78
- Reports/room-swan-clear-20261221/run.ps1  fb878115091d0cff568495a27a2b451a13988a17bf49bc85571602fda94ed707
- Reports/room-swan-clear-20261221/samples.tsv  87dfe9b39da17371b9eccdad20908e99ced7c021cfdd96a2ba90cd7cd6bfeb03
- Reports/room-swan-clear-20261221/states.tsv  ea4d3b9f66d9b651b8ce494a682afbc8ba60046ca3a858855b9c2a07c957f9b1
- Reports/room-swan-clear-20261221/verify.py  d2be6b446894052543b28981c96fd07c8a79b020f0a528fcb3ccc841a3a0a729
