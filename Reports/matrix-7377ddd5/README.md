# PICO 7377ddd5 手势测试表

[下载后离线打开记录表](PICO-7377ddd5.html)。选择 Statue → Virtual test，在 D 项展开四张对照图。分别测试 Marble statue 和 Bronze beast 的默认状态及 Fit、Plane 校准后效果。记录只保留在页面内，关闭前请导出 JSON。其他场景可另测，未测试请保留默认值。

版本 mr/jc d21214ff69ad4248364e10cbd1a57c2b58f80e2c。APK SHA256 7377ddd547f04e0efd9c604bdc37d236bfe51f0c508317270782fded1e74f618。编辑器复测时间 2026-12-21T19:29:14.8920482Z，与 Git 对照 1860 项，另有两项 Editor 测试文件，隔离工程还原 1840 项。保存的 Bridge 菜单进入六个场景，四季树和打人柳共用树场景。七组共 28 项模拟动作通过触发及状态断言。打火机四项暂停。

已查看 [28 图总览](overview.png) 和[石像 D 原图](Statue-D.png)。六朵荷花都在取景范围，树刚长出。展开图取自同一脚本的[校准复测](../statue-fit-20261222/README.md)。树的换季、柳枝运动、糖果雨右缘、铜兽亮度和遮挡待真机观察。静态图不能证明动画及透视通过。

verify.py 1 依赖本机工程和日志。build_sheet.py 读取上一版模板及校准图，verify_review.py 核对矩阵、截图与页面。node test_export.cjs 用模拟 DOM 检查空白、独立计数、版本和导出数据，未在头显浏览器实测。表内 28 项和 4 项花园补测均为虚拟目标自报，不能替代实物定位验证。evidence.json SHA256 ff51121923ab4ffca69417e7e52ace3f52232fa5499ede29ae322c39a92d1f7d。
