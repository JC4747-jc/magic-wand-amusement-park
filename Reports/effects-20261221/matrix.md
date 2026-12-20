# HCI 手势与画面核对

需求版本 eae26868f857a7607a9fa2973fe9bc88c0260740，Android 源码 72cd28327be6e7fecf8988b38a1c5305a87732a1。A 捏合松开，B 画圈，C 横挥，D 握拳张开。

六场景使用 Unity 虚拟目标和合成手势。打人柳使用固定图片推理和合成手势。每行只记录测试范围，全部缺少 PICO 实机验收。

|案例|手势|目标|证据|
|---|---|---|---|
|LighterDemon|A|焦炭火|用户暂停，未执行|
|LighterDemon|B|翅膀咳嗽烟|用户暂停，未执行|
|LighterDemon|C|躲闪|用户暂停，未执行|
|LighterDemon|D|爆炸净化开花|用户暂停，未执行|
|WhompingWillow|A|黑暗风|[固定双目图 YOLO](../canopy-menu-20261221/willow2-result.txt)|
|WhompingWillow|B|枝条抽打|[固定双目图 YOLO](../canopy-menu-20261221/willow2-result.txt)|
|WhompingWillow|C|树疤呼吸|[固定双目图 YOLO](../canopy-menu-20261221/willow2-result.txt)|
|WhompingWillow|D|封印宝箱|[固定双目图 YOLO](../canopy-menu-20261221/willow2-result.txt)|
|PixelCritter|A|8bit|[Bugsa](ab-effects.txt) ParkBugs 1 Insect: 8bit voxel appearance|
|PixelCritter|B|卡顿舞|[Bugsb](ab-effects.txt) ParkBugs 2 Accepted: Awaken|
|PixelCritter|C|眩晕|[Bugsc](c-effects.txt) ParkBugs pass=1 observed=True angle=179.1239 season=0 growth=0.45 feedback=Accepted: Wind / ParkBugs pass=2 observed=True angle=179.1077 season=0 growth=0.45 feedback=Accepted: Wind|
|PixelCritter|D|爆金币|[Bugsd](d-effects.txt) ParkBugs 1 +100 virtual EXP / coins; physical insect remains visible|
|HistoricStatue|A|卡通|[Statuea](ab-effects.txt) ParkStatue 1 Statue: cartoon appearance|
|HistoricStatue|B|伸懒腰|[Statueb](ab-effects.txt) ParkStatue 2 Virtual statue: stretching and returning to rest|
|HistoricStatue|C|讲史|[Statuec](c-effects.txt) ParkStatue pass=1 observed=True angle=0 season=0 growth=0.45 feedback=I watched the seasons from a quiet pedestal. / ParkStatue pass=2 observed=True angle=0 season=0 growth=0.45 feedback=I watched the seasons from a quiet pedestal.|
|HistoricStatue|D|荷花许愿树|[Statued](d-effects.txt) ParkStatue 2 Virtual lotus wish tree unfolding on the confirmed ground|
|Bedroom|A|水彩/赛博|[Rooma](ab-effects.txt) ParkRoom 1 Room: watercolor wash|
|Bedroom|B|落地窗|[Roomb](ab-effects.txt) ParkRoom 2 Room photo gathers at casting hand, then releases into the virtual window|
|Bedroom|C|水母灯|[Roomc](c-effects.txt) ParkRoom pass=1 observed=True angle=0 season=0 growth=0.45 feedback=Room: jellyfish lamp floating / ParkRoom pass=2 observed=True angle=0 season=0 growth=0.45 feedback=Room: jellyfish lamp floating|
|Bedroom|D|糖果雨|[Roomd](d-effects.txt) ParkRoom 2 Room: candy rain below confirmed ceiling|
|DeskPlant|A|选中|[Planta](ab-effects.txt) ParkPlant 1 Plant selected|
|DeskPlant|B|拟人说话|[Plantb](ab-effects.txt) ParkPlant 2 Virtual plant: A little light helps me grow.|
|DeskPlant|C|长大/幼苗|[Plantc](c-effects.txt) ParkPlant pass=1 observed=True angle=0 season=0 growth=1 feedback=Plant growing / ParkPlant pass=2 observed=True angle=0 season=0 growth=0 feedback=Plant returning to seedling|
|DeskPlant|D|去掉效果|[Plantd](d-effects.txt) ParkPlant 2 Plant effects cleared; placement retained|
|MangaPet|A|漫画描边|[Peta](ab-effects.txt) ParkPet 1 Pet: manga outline|
|MangaPet|B|梦境泡|[Petb](ab-effects.txt) ParkPet 2 Dream opened; swipe to pop|
|MangaPet|C|戳破|[Petc](c-effects.txt) ParkPet pass=1 observed=True angle=3.12821 season=0 growth=0.45 feedback=Dream popped / ParkPet pass=2 observed=True angle=2.897228 season=0 growth=0.45 feedback=Dream popped|
|MangaPet|D|好感+1|[Petd](d-effects.txt) ParkPet 1 Accepted: Reward|
|SeasonTree|A|动漫季|[Treea](ab-effects.txt) ParkTree 1 Season tree: anime canopy|
|SeasonTree|B|拟人|[Treeb](ab-effects.txt) ParkTree 2 Season tree awakened|
|SeasonTree|C|春夏秋冬|[Treec](c-effects.txt) ParkTree pass=1 observed=True angle=0 season=0.25 growth=0.45 feedback=Season: Summer / ParkTree pass=2 observed=True angle=0 season=0.5 growth=0.45 feedback=Season: Autumn|
|SeasonTree|D|风吹落叶|[Treed](d-effects.txt) ParkTree 1 Seasonal gust: falling foliage|
