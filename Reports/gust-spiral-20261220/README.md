# 四季树 D · 银杏旋风

2026-12-20，来源 mr/jc 641ccadfd67892cd047c92ae4af8c18b07110279。保留 D 握拳再张开触发阵风。秋季 18 片内圈叶向风轴聚拢，6 片外圈叶延展轮廓，随后散开、翻转下落。沿用 2.4 秒期限和 32 对象池。未增加手势或改变打人柳分支。

![秋风透视检查](gust.gif)

- v1 存在树冠遮挡和画面边缘截断。v2 提前顺风漂移，缩短末段位移。使用 39° 透视检查相机，保留青色定位标记和部分菜单边缘。28 帧抽看 9 帧，预览按采样时间播放。未测头显帧率。
- 0.6 米测试树高。内圈叶沿世界水平面相对自身质心的平均半径在 0.386、0.896、1.737 秒分别为 10.88、5.00、16.61 厘米。使用 X、−Z 计算绕正 Y 的有符号角度，累计 5.66 至 6.24 弧度。24 片叶运动，平均高度递减，终止回收，冬季零叶，撤销和重置通过。
- 保存的 ParkTree 原接收器回放公开 Miti360 重复双目图的 140 条 PICF 回包，合成姿态与手势，秋冬各一次 D 事件。没有现场识别、Bridge 入口、Android 或 PICO 验收。验证依赖本机工程、历史清单及原始帧。1860 输入，53 项临时差异恢复，最低采样可用内存 5.64 GiB。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  ed7e26ec3e7ce920fa5ada4a5382e7c9338b526beca515d12c5c929eff777b79
- Reports/gust-spiral-20261220/verify.py  233c1eeb12d31f1e12aae66e129fe3f138146df2addad3595785605412324298
- Reports/gust-spiral-20261220/run.ps1  a31db35a46a9432835809d06e557a78695df000954d06ac91743240910352e8a
- Reports/gust-spiral-20261220/winter.cs  f4a2f7e34e252bff8f843d9a1d36fcaefdf16e97362b40550c19428a0203f8ce
- Reports/gust-spiral-20261220/gust.gif  782baaad6af20e46dad6c5ce08c48243a6a71f70e4e703f48add86d5ddaa8bf1
- Reports/gust-spiral-20261220/winter-gust.txt  2a6519d92d64d0312179c19fc127fb78740d4e2fecc45f37d56dfbfd745ea405
- Reports/gust-spiral-20261220/winter-gust.png  7be04ccd32f6e3b6ef67eb22490f908c7ea185ef226ed577e7fe4e5304e9a65e
- Reports/gust-spiral-20261220/fall.txt  b1d9813338850f33874a3d2de71f9b7b851edba3563e33dd1c1abbc102ff126c
- Reports/gust-spiral-20261220/orbit.txt  a46d24db08f6cad6e6e40e35aef4f120123d8908c789d9f3e4e6f929c6cf0f55
- Reports/gust-spiral-20261220/gust-motion.txt  51ea37b43968ce60d38ed678ceac4c7f1e4c69a083a7ceb7f72361983b8c6dfc
- Reports/gust-spiral-20261220/result.txt  d5c00de22bedf6ab41ca4cca8bf951a85313921d0f36a3f6b422929388bdeb2d
- Reports/gust-spiral-20261220/public-picf-chain.txt  c3ff7d4fddc2f7250a14daa0408a3dc9d123552fe2d407fa363cc2f1188d3c9d
- Reports/gust-spiral-20261220/gesture-timing.txt  2af605f5572d96e5ee880f1bb9d997ad27ceb9db9b3622358d4e4724099a017b
- Reports/gust-spiral-20261220/evidence.json  4f7c035f9fbb93e05f5cffe45344b05da02d8d0e09b890832b32a8297aa8d6d4
