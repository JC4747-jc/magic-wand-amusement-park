# 出租屋与植物同一目标重新确认

2026-12-20，基于 mr/jc a6b6b6c1d0c35b25beb2710c276b674273a0909c。保留共享控制器更新和原始识别门槛。仅修改编辑器测试。BridgeStereoFusion 菜单进入对应场景，Unity JPEG 发送、TCP 回包、CPU YOLO 和双目定位使用项目链路。两条线路分别重复一张校准彩色图，搭配对应的公开双目数据。头位姿、手势和中断为测试输入，未接头显或实拍变化视频。

- 出租屋 74 次回包，椅子 ID 稳定。四效并存，停发后效果和手动平面清除。3 次确认后同一目标恢复，未重新放置墙面时 B 仍拒绝，新 A 可改变风格。r1 截图附近收到过期定位，r2 在首次请求前预热相机，放置截图避开未完成的请求。已看 room.png 六帧，黑色区域是合成图底色。
- 植物 174 次回包，两盆中选定右侧目标。普通植物和点云花分别完成 A/B/C/D，2048 点重组。中断后旧语音和校准清除，3 次确认后同 ID 恢复。新 B 触发语音，嘴部幅度最高观察值 0.966。已看 plant.png 十二帧。r2 误配 Jadeplant 单盆图，r3 改用 Plants 校准对后发现最后截图阶段仍暂停发图。r4 在恢复时解除植物测试截图等待。未改变产品逻辑。

本机既有 D 盘环境在仓库根依次执行 python Reports/return-live-20261220/live.py room 及 plant。每次用新运行编号，单任务。verify.py room 与 verify.py plant 核对回包、手势、恢复、输入及还原。运行编号是证据路径的一部分。出租屋运行早于植物专用等待判断，校验器还原该段旧字节逐项比对。两次各 1864 项输入，隔离工程 1840 项恢复。最低采样可用内存 4.56 GiB。详见两份 checks.json 及 trace.txt。未重新打包或验证 PICO。

## SHA256

- Assets/Editor/CalibratedRoomMagicChainChecks.cs  c9bc1328c3ae14b732b42e830ff8e99159dd5171e2529395b432d076483e1dad
- Reports/return-live-20261220/run.ps1  ebabe0971b692ec7a6e58e690fafcad87a1ca7cccc709102c8255583e2e05a91
- Reports/return-live-20261220/live.py  1c1aaed68cdbade30dd2907f169fdeef45f7f6227dce867f6fed5deeae1a6610
- Reports/return-live-20261220/verify.py  7d195a67a1c5b129edcb75bc3d81d7ed862c1c6848e9d1dc289c9a972b4a1ebf
- Reports/return-live-20261220/room.png  deab164d7e819cceba53af5bed8e5e22cf3b0d2ab244e71515e2ba5bbb2d79ca
- Reports/return-live-20261220/room-trace.txt  ba8792ed28b178fa31c192514695ed5126daace82a9bc2f2e272e845f500114d
- Reports/return-live-20261220/room-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/return-live-20261220/room-checks.json  d6fd22562a9c16b7b36556be31486cf1ecc36359a28be0169b94377dcf0bf392
- Reports/return-live-20261220/plant.png  8f9b683c19e5b62e81ecce8038abe29ff4932a598e9ea93d2e154299730f5197
- Reports/return-live-20261220/plant-trace.txt  7e00c14d5f0d1c20da5ad608820a07d69ffcdf39336560cd519a8d43fc514429
- Reports/return-live-20261220/plant-result.txt  918c35797194ddcd26c2f8ea97c831c9dc7a979a8f11402939e8bf65657f7285
- Reports/return-live-20261220/plant-checks.json  cf1b547855d99cb1104b84f6f9d1d7c903e99f916f69499297695a3b83e1aaac
