#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成「半导体设备与材料」深度图谱页（三视图 + 节点抽屉 + 标的筛选）。
数据口径 2026-12-01；只做产业位置与验证状态，不做估值结论。
"""
import io, json, os
from build_site import CSS, ROOT

STAGES = [
    ("材料与耗材", "硅片、光刻胶、特气、CMP 材料、湿化学品", "5 个环节"),
    ("前道设备", "光刻、刻蚀、薄膜、注入、热处理、CMP、清洗、量检测", "10 个环节"),
    ("先进封装", "混合键合、TSV、等离子切割", "1 个环节"),
    ("零部件与厂务", "腔体、管阀、电源、真空泵、气体输送", "2 个环节"),
]

def T(name, code, role, edge, prog, prio="P1"):
    return dict(name=name, code=code, role=role, edge=edge, prog=prog, prio=prio)

NODES = [
 dict(id="wafer", stage=0, name="大硅片", value="2%", loc="部分国产",
  role="所有前道工艺的起点，300mm 抛光片/外延片决定缺陷密度与平坦度。",
  tech=["300mm 直拉（CZ）", "区熔（FZ）", "抛光片 / 外延片", "SOI"],
  hard=["缺陷与 COP 控制：金属杂质、晶体原生凹坑直接吃良率。", "平坦度与表面粗糙度要到亚纳米级，抛光与清洗是隐性门槛。", "12 英寸正片认证周期长，客户切换成本高。"],
  tickers=[T("沪硅产业","688126","300mm 硅片","国内 12 英寸硅片主要供应商，正片已进逻辑/存储产线","300mm 产能爬坡与客户认证推进（2026）","P0"),
           T("立昂微","605358","硅片 + 功率","12 英寸硅片与功率器件一体化，外延片配套","12 英寸扩产与外延片放量（2026）"),
           T("TCL中环","002129","半导体硅片","8/12 英寸硅片，区熔与直拉双线","半导体硅片业务独立推进（2025—2026）"),
           T("神工股份","688233","硅电极/硅材料","刻蚀用单晶硅电极，耗材属性","刻蚀扩产带动硅电极需求（2026）")],
  metrics=["12 英寸正片国产化率与月产能", "硅片现货价格与客户库存", "沪硅/立昂微 12 英寸出货结构"]),

 dict(id="photomask", stage=0, name="光刻胶与掩膜", value="材料", loc="<10%",
  role="图形转移的感光材料；ArF/EUV 胶与掩膜版是材料端最硬的卡口。",
  tech=["KrF / ArF 干式", "ArF 浸没", "EUV 胶（研发）", "掩膜版 / 纳米压印"],
  hard=["树脂、光酸（PAG）与溶剂体系配方，决定分辨率与线宽粗糙度。", "金属离子与颗粒要到 ppt 级，批次一致性比单点性能更难。", "EUV 胶国内仍在研发，量产验证链条长。"],
  tickers=[T("彤程新材","603650","光刻胶平台","北京科华 ArF/KrF 胶，国内半导体光刻胶主要供应商","ArF 胶客户导入与产能建设（2026）","P0"),
           T("南大光电","300346","ArF 胶/前驱体","ArF 光刻胶与 MO 源、特气多线布局","ArF 胶验证与前驱体放量（2026）"),
           T("晶瑞电材","300655","光刻胶/湿化学","KrF 胶与超净高纯试剂","KrF 胶上量与湿化学品扩产（2025—2026）"),
           T("上海新阳","300236","ArF 胶/电镀液","光刻胶与铜互连电镀液双线","ArF 胶验证进展（2026）"),
           T("苏大维格","300331","纳米压印","纳米压印与微纳光学，非主流光刻路线","纳米压印设备/材料进展（2025—2026）")],
  metrics=["ArF/KrF 胶国产份额与客户验证节点", "光刻胶树脂/光酸自供比例", "晶圆厂胶料库存与切换意愿"]),

 dict(id="gas", stage=0, name="电子特气", value="材料", loc="约 30%—40%",
  role="刻蚀、沉积、掺杂的工艺气体；纯度与稳定供应决定良率。",
  tech=["氟系（NF3/WF6）", "含氯/含硅气体", "混合气 / 激光气", "前驱体"],
  hard=["6N 级纯度、金属离子与水分控制。", "特气包装、储运与安全资质，客户切换要重新认证。", "钨、稀土等资源管制会改变成本与供应格局。"],
  tickers=[T("中船特气","688146","氟系特气","NF3、WF6 龙头，存储刻蚀/沉积刚需","WF6 价格与出口管制下的份额变化（2026）","P0"),
           T("华特气体","688268","综合特气","品类最全的民营特气之一，光刻气配套","新品导入与海外客户拓展（2026）"),
           T("金宏气体","688106","综合气体","大宗与电子特气并举，区域供气","电子特气占比提升（2025—2026）"),
           T("雅克科技","002409","前驱体/特气","前驱体与电子特气平台，存储客户绑定","前驱体放量与存储扩产配套（2026）")],
  metrics=["特气价格（WF6/NF3）与出口管制清单", "晶圆厂气体招标与国产份额", "前驱体新品验证节点"]),

 dict(id="cmpmat", stage=0, name="CMP 材料与靶材", value="材料", loc="抛光液 30%+ / 靶材 30%+",
  role="抛光液、抛光垫与高纯靶材，属于重复消耗，随产能利用率放大。",
  tech=["抛光液（介质/金属）", "抛光垫", "超高纯靶材", "清洗液"],
  hard=["磨料粒径与分散稳定性，直接决定缺陷与去除速率。", "抛光垫孔隙率与硬度一致性，国产化率仍低。", "靶材纯度 5N—6N、晶粒取向与焊接工艺。"],
  tickers=[T("安集科技","688019","CMP 抛光液","国内抛光液主力，先进制程与存储客户覆盖","新品（钨/介电）放量与客户扩展（2026）","P0"),
           T("鼎龙股份","300054","抛光垫/清洗液","国内抛光垫主要供应商，耗材属性强","抛光垫产能与新品验证（2026）"),
           T("江丰电子","300666","超高纯靶材","半导体靶材龙头，配套先进制程","靶材扩产与零部件延伸（2026）"),
           T("有研新材","600206","靶材/稀有金属","靶材与稀有金属材料平台","靶材客户导入（2025—2026）")],
  metrics=["抛光液/垫国产份额与单价", "12 英寸晶圆月产能利用率", "靶材出口与资源价格"]),

 dict(id="wetchem", stage=0, name="湿电子化学品", value="材料", loc="约 40%—50%",
  role="显影液、蚀刻液、电镀液与清洗剂，贯穿光刻、刻蚀、铜互连。",
  tech=["显影液（TMAH）", "铜电镀液", "蚀刻/清洗剂", "超纯试剂"],
  hard=["ppt 级金属离子与颗粒，包装与输送环节二次污染。", "配方与工艺窗口绑定，换供应商需整线验证。", "铜互连添加剂体系专利与配方壁垒。"],
  tickers=[T("格林达","603931","显影液","TMAH 显影液主力，面板/半导体双用","半导体级显影液放量（2026）"),
           T("上海新阳","300236","电镀液","铜互连电镀液与清洗液，先进封装配套","电镀液客户导入（2026）"),
           T("晶瑞电材","300655","超纯试剂","超净高纯试剂品类全","湿化学品扩产（2025—2026）")],
  metrics=["湿化学品国产份额", "晶圆厂化学品招标价格", "电镀液/显影液客户验证"]),

 dict(id="litho", stage=1, name="光刻", value="约 20%", loc="<1%",
  role="把掩膜图形转移到晶圆，价值量与壁垒最高的前道环节；国产仍在成熟制程。",
  tech=["DUV 干式", "DUV 浸没", "EUV（未国产化）", "电子束直写 / 纳米压印"],
  hard=["光源、投影物镜、双工件台三大子系统，精度到纳米级。", "浸没式流场、温控与掩膜保护，工程化难度极高。", "EUV 光源与光学系统国内短期难以突破，是最大空白。"],
  tickers=[T("茂莱光学","688502","精密光学","光刻/检测用精密光学镜头与组件","半导体光学订单占比提升（2026）"),
           T("福晶科技","002222","光学晶体","激光与非线性光学晶体，光源配套","紫外/深紫外光学元件（2025—2026）"),
           T("苏大维格","300331","纳米压印","非主流光刻路线，微纳图形化","纳米压印整机/材料进展（2026）")],
  metrics=["DUV 国产机台交付与验证节点", "光刻胶/掩膜版配套国产化", "出口管制与许可变化"]),

 dict(id="track", stage=1, name="涂胶显影", value="约 3%—5%", loc="约 6%",
  role="与光刻机联机的 Track 设备，负责涂胶、烘烤、显影，节拍必须匹配光刻。",
  tech=["前道 Track", "先进封装厚胶", "浸没式配套", "喷胶/节省胶"],
  hard=["涂布均匀性与颗粒控制，膜厚偏差直接影响线宽。", "与光刻机联机通信、产能节拍匹配，切换成本高。", "东京电子全球份额约 87%，客户验证周期长。"],
  tickers=[T("芯源微","688037","前道涂胶显影","国产前道 Track 代表，打破 TEL 垄断","前道 Track 客户验证与放量（2026）；已并入北方华创体系","P0")],
  metrics=["前道 Track 国产机台验收数", "与光刻机联机良率", "先进封装厚胶需求"]),

 dict(id="etch", stage=1, name="刻蚀", value="约 20%—22%", loc="31%—50%",
  role="图形转移的核心，存储 3D 化后高深宽比刻蚀成为主战场。",
  tech=["CCP（高能）", "ICP（低能）", "ECR/微波", "气体团簇离子束", "化学气相刻蚀"],
  hard=["高深宽比（60:1→90:1→140:1）下的形貌与选择比控制。", "刻蚀均匀性到埃米级，边缘与中心差异决定良率。", "静电吸盘、射频电源等核心零部件仍受交期约束。"],
  tickers=[T("北方华创","002371","ICP/CCP/ECR","国内产品线最全，ICP 主导；2026-03 发 NMC612H，2026-10 发 12 英寸 ECR","2026Q1 营收 103.23 亿元 +26%；2025 刻蚀收入超百亿","P0"),
           T("中微公司","688012","CCP/ICP","5nm 量产验证，60:1 量产、90:1 验证、140:1 结果","2026 前三季营收 103.26 亿元 +28%；累计 9300 反应台/220 条线","P0")],
  metrics=["存储客户高深宽比机台验收", "刻蚀国产份额与招标价格", "零部件交期与毛利率"]),

 dict(id="depo", stage=1, name="薄膜沉积", value="约 20%", loc="约 27%",
  role="PECVD/ALD/PVD/EPI 生长功能薄膜；3D 存储与先进逻辑拉动 ALD、金属化。",
  tech=["PECVD", "LPCVD", "ALD（钨/钼）", "PVD", "外延 EPI"],
  hard=["高深宽比台阶覆盖率与膜厚均匀性。", "ALD 前驱体与源温控，颗粒与批次一致性。", "金属化从钨向钼迁移，工艺窗口尚未定型。"],
  tickers=[T("拓荆科技","688072","PECVD/ALD/键合","国内薄膜主力，PECVD/ALD 量产，混合键合先发","2026Q1 营收 11.12 亿元 +57%；2025 末在手订单 110 亿元","P0"),
           T("北方华创","002371","PVD/ALD/LPCVD","PVD 交付破千台，2026-07 发全石英立式氮化硅 LPCVD","2025 薄膜收入超百亿；2026 新品密集","P0"),
           T("中微公司","688012","钨/钼 CVD、PECVD","钨系列 500+ 反应台，钼 ALD 进线验证，PECVD 16 反应台","2026Q3 钨/钼新品放量，PECVD 客户验证","P0")],
  metrics=["PECVD/ALD 国产份额", "存储客户钨/钼金属化订单", "薄膜设备毛利率与交期"]),

 dict(id="implant", stage=1, name="离子注入", value="约 3%—5%", loc="约 10%—20%",
  role="掺杂改变导电类型，大束流/高能/低温三条路线分工明确。",
  tech=["大束流", "高能", "低温注入", "等离子掺杂"],
  hard=["能量纯度与金属污染控制，束流稳定性决定剂量均匀性。", "高能机台体积大、零部件多，交期长。", "客户对剂量重复性要求极高，验证周期长。"],
  tickers=[T("万业企业","600641","离子注入","凯世通离子注入机，国产替代主力","2026 年新机型验证与订单（公司披露）","P1")],
  metrics=["离子注入国产机台验收", "存储/逻辑客户掺杂工艺导入", "在手订单与交期"]),

 dict(id="thermal", stage=1, name="热处理/氧化", value="约 3%—5%", loc="较高",
  role="氧化、扩散、退火与立式炉，决定结深、界面态与应力。",
  tech=["立式炉", "快速热处理 RTP", "氧化/扩散", "氮化/应力和退火"],
  hard=["炉管温度均匀性与颗粒控制。", "大尺寸晶圆翘曲与热应力管理。", "成熟环节国产化高，增量更多来自存储扩产。"],
  tickers=[T("北方华创","002371","立式炉/氧化","立式炉交付破千台，热处理平台完整","2025 立式炉交付超 1000 台","P1")],
  metrics=["立式炉交付台数", "存储扩产炉管招标", "温度均匀性指标"]),

 dict(id="cmp", stage=1, name="CMP", value="约 8%（含清洗）", loc="约 39%",
  role="每层图形后磨平表面，是光刻/刻蚀/薄膜可重复的前提。",
  tech=["介质 CMP", "金属 CMP", "混合键合前 CMP", "终点检测"],
  hard=["全局平坦度与碟形/侵蚀控制。", "抛光压力与转速窗口窄，缺陷与去除速率要同时满足。", "抛光头、抛光垫等耗材与设备协同。"],
  tickers=[T("华海清科","688120","12 英寸 CMP","国内 12 英寸 CMP 主要商用供应商，向减薄/清洗延伸","2026Q1 营收 12.01 亿元；5 月末在手 74.81 亿元；离子注入在手 +116%","P0"),
           T("中微公司","688012","CMP（众硅）","2026-06 完成杭州众硅并购，干法+湿法平台","CMP 机台在逻辑/存储客户认证中","P1"),
           T("盛美上海","688082","CMP/抛铜","电镀与湿法平台，向 CMP 延伸","CMP 新品客户验证（2026）")],
  metrics=["CMP 国产份额与机台验收", "混合键合前 CMP 需求", "耗材（抛光垫/液）配套"]),

 dict(id="clean", stage=1, name="清洗", value="约 8%（含 CMP）", loc="29%—50%",
  role="每一步都要清洗，步骤占全流程 30% 以上，湿法占九成。",
  tech=["单片清洗", "槽式清洗", "兆声波", "超临界 CO2"],
  hard=["颗粒去除与表面/图形损伤的平衡。", "高深宽比结构内残留物去除。", "超纯水与化学品纯度、二次污染控制。"],
  tickers=[T("盛美上海","688082","单片/槽式清洗","全球清洗设备第四（Gartner 2025），单片+槽式+电镀平台","2025 营收 67.86 亿元 +21%；2026-09 在手 170.73 亿元 +88%","P0"),
           T("芯源微","688037","前道清洗","物理清洗与前道 Track 协同","前道清洗客户导入（2026）"),
           T("至纯科技","603690","湿法/高纯系统","湿法清洗与高纯工艺系统","高纯系统订单与湿法设备验收（2026）")],
  metrics=["清洗机台国产份额", "先进制程清洗步骤数", "在手订单与交期"]),

 dict(id="metro", stage=1, name="量检测", value="约 11%—13%", loc="约 10%",
  role="缺陷、线宽、膜厚、形貌的在线检测，是良率爬坡的眼睛。",
  tech=["光学图形/无图形检测", "OCD 膜厚/线宽", "CD-SEM", "电子束缺陷复检", "X-ray"],
  hard=["灵敏度与吞吐的取舍，先进节点缺陷尺寸到纳米级。", "算法与 recipe 积累，客户工艺绑定深。", "KLA 主导，国产替代空间大但验证慢。"],
  tickers=[T("中科飞测","688361","光学检测","无图形/图形晶圆缺陷检测与三维形貌，国产量检测代表","2026 年新机型与客户拓展（公司披露）","P0"),
           T("精测电子","300567","OCD/CD-SEM","显示检测起家，半导体量检测多线布局","半导体量检测订单占比提升（2026）"),
           T("中微公司","688012","CD-SEM","一年多开发出 CD-SEM Alpha 机台，向 HV-SEM/DR-SEM 延伸","2026Q3 CD-SEM Alpha 客户验证","P1")],
  metrics=["量检测国产份额", "缺陷检测灵敏度/吞吐", "客户验证与重复订单"]),

 dict(id="bond", stage=2, name="先进封装与键合", value="封装环节", loc="局部突破",
  role="混合键合、TSV、2.5D/3D 与等离子切割，是延续摩尔定律的另一条路。",
  tech=["混合键合", "TSV 深硅刻蚀", "2.5D/3D 集成", "等离子切割", "面板级封装"],
  hard=["对准精度到亚微米，表面洁净度与翘曲控制。", "混合键合前 CMP 与清洗必须同步达标。", "面板级/大尺寸封装设备与材料尚未定型。"],
  tickers=[T("拓荆科技","688072","混合键合","拓荆键科专注先进键合，大基金三期首单","2025-09 大基金三期投资拓荆键科；键合设备验证中","P0"),
           T("北方华创","002371","混合键合","2026-10 全资收购诺合键维，补齐键合","2026-10 键合业务落地","P1"),
           T("中微公司","688012","TSV/等离子切割","Primo Matrix 双反应台等离子切割，5μm 切割道","2026-11 首台付运封装客户","P1")],
  metrics=["混合键合设备验收与 HBM 配套", "先进封装资本开支", "TSV/切割设备订单"]),

 dict(id="parts", stage=3, name="关键零部件", value="设备成本 60%+", loc="约 7%",
  role="腔体、管阀、射频电源、静电吸盘、真空泵，决定设备交期与毛利。",
  tech=["铝合金腔体/结构件", "真空阀/管件", "射频电源", "静电吸盘", "真空泵"],
  hard=["洁净度、耐腐蚀与颗粒控制，认证周期长。", "射频匹配与电源稳定性，直接影响等离子体均匀性。", "海外交期拉长，国产替代窗口打开但产能爬坡慢。"],
  tickers=[T("富创精密","688409","腔体/结构件","半导体设备精密零部件平台，腔体与模组","2026 年零部件紧缺下加速导入","P0"),
           T("新莱应材","300260","真空腔体/管阀","洁净管阀与真空腔体，设备厂配套","国产替代订单增长（2026）"),
           T("正帆科技","688596","气体输送系统","高纯气体/前驱体输送与工艺设备","前驱体输送与设备订单（2026）"),
           T("英杰电气","300820","射频/电源","半导体与光伏电源，射频匹配","半导体电源收入占比提升（2026）"),
           T("汉钟精机","002158","真空泵","真空泵国产化，设备厂配套","半导体真空泵放量（2026）")],
  metrics=["零部件国产化率（7.1% 起点）", "设备厂交期与库存", "射频电源/腔体验证节点"]),

 dict(id="facility", stage=3, name="厂务与洁净室", value="厂房投资", loc="较高",
  role="洁净室、气体/化学品输送、超纯水，决定整线良率与建设周期。",
  tech=["洁净室工程", "高纯气体输送", "化学品供应", "超纯水"],
  hard=["洁净度等级与微振控制。", "大宗气体/特气安全与冗余设计。", "扩产周期短，厂务交付常成为投产瓶颈。"],
  tickers=[T("亚翔集成","603929","洁净室工程","半导体洁净室工程总包","晶圆厂扩产订单（2026）"),
           T("至纯科技","603690","高纯工艺系统","高纯气体/化学品输送与湿法设备","系统订单与验收（2026）"),
           T("正帆科技","688596","气体/化学品输送","前驱体输送与厂务系统","厂务系统订单（2026）")],
  metrics=["晶圆厂新建/扩建项目数", "洁净室与厂务招标金额", "投产延期情况"]),
]

ROUTES = [
 ("光刻","DUV 干式","量产","上海微电子（成熟制程，未上市）","分辨率/套刻精度"),
 ("光刻","DUV 浸没","导入","上海微电子；光学配套茂莱、福晶","NA 0.93、套刻 <2nm"),
 ("光刻","EUV","未国产化","空白，依赖 ASML","13.5nm 光源、镜片"),
 ("光刻","纳米压印/电子束","研发/特殊应用","苏大维格等","线宽/吞吐"),
 ("涂胶显影","前道 Track","导入","芯源微","膜厚均匀性、联机节拍"),
 ("涂胶显影","先进封装厚胶","量产导入","芯源微","厚胶平整度、产能"),
 ("刻蚀","CCP 高能","量产","中微、北方华创","深宽比、选择比"),
 ("刻蚀","ICP 低能","量产","北方华创、中微","均匀性、损伤"),
 ("刻蚀","ECR/微波","新品","北方华创（2026-10）","等离子体密度、低损伤"),
 ("刻蚀","气体团簇离子束","新品","北方华创（2026-06）","原子级抛光/刻蚀"),
 ("刻蚀","化学气相刻蚀","新品","中微（2026）","高选择比、无损伤"),
 ("薄膜","PECVD","量产","拓荆、中微、北方华创","沉积速率、均匀性"),
 ("薄膜","ALD（钨/钼）","量产/验证","中微、拓荆、北方华创","台阶覆盖、源温控"),
 ("薄膜","PVD","量产","北方华创、中微（CuBS）","靶材利用率、膜质"),
 ("薄膜","外延 EPI","验证","中微、北方华创","厚度/掺杂均匀性"),
 ("离子注入","大束流/高能/低温","量产/导入","万业企业（凯世通）","能量纯度、剂量重复性"),
 ("CMP","介质/金属 CMP","量产","华海清科、中微（众硅）","平坦度、缺陷"),
 ("CMP","混合键合前 CMP","导入","华海清科","亚纳米粗糙度"),
 ("清洗","单片/槽式/兆声","量产","盛美、芯源微、至纯","颗粒去除、损伤"),
 ("量检测","光学图形/无图形","量产/导入","中科飞测、精测","灵敏度、吞吐"),
 ("量检测","CD-SEM/电子束","研发/Alpha","中微、精测","线宽精度、复检速度"),
 ("封装","混合键合","导入","拓荆键科、北方华创（诺合键维）","对准精度、翘曲"),
 ("封装","TSV/等离子切割","量产/导入","中微（Primo Matrix）","深宽比、切割道 5μm"),
 ("材料","300mm 硅片（CZ/FZ）","量产","沪硅、立昂微、TCL中环","缺陷密度、平坦度"),
 ("材料","KrF/ArF 光刻胶","导入","彤程、南大、晶瑞、上海新阳","分辨率、LWR"),
 ("材料","电子特气纯化","量产","中船特气、华特、金宏、雅克","6N 纯度、金属离子"),
 ("材料","抛光液/抛光垫","量产","安集、鼎龙","去除速率、缺陷"),
 ("材料","高纯靶材","量产","江丰、有研新材","5N—6N、晶粒取向"),
 ("零部件","腔体/管阀/电源/泵","导入","富创、新莱、正帆、英杰、汉钟","洁净度、交期"),
]

PICKS = [
 ("北方华创","002371","刻蚀+薄膜+炉管平台","存储扩产下单品类最多，平台化摊薄研发；2026Q1 +26%","季度订单/合同负债；毛利率是否止跌","毛利率继续下滑、存储招标份额被中微/拓荆分流"),
 ("中微公司","688012","刻蚀+薄膜+量检测","90:1 验证、140:1 结果、钨/钼金属化放量；前三季 +28%","存储客户 90:1 验收；钼 ALD 重复订单","存储订单增速回落、新品验证延期"),
 ("拓荆科技","688072","PECVD/ALD/混合键合","Q1 +57%，在手 110 亿；键合卡位 HBM/3D","混合键合设备验收；合同负债","键合验证失败、PECVD 份额被中微侵蚀"),
 ("盛美上海","688082","清洗+电镀+CMP","全球清洗第四，在手 170.73 亿 +88%，新签 +147%","季度新签订单；先进封装电镀放量","新签订单增速转负、清洗价格战"),
 ("华海清科","688120","CMP+离子注入","12 英寸 CMP 主要商用供应商，在手 74.81 亿；离子注入 +116%","CMP 验收台数；上海基地投产","CMP 份额被众硅分流、扩产延期"),
 ("中科飞测","688361","量检测","量检测国产化仅 10%，稀缺性最强","新机型验收；重复订单","客户验证不及预期、KLA 降价"),
 ("芯源微","688037","涂胶显影","前道 Track 国产化率仅 6%，弹性最大","前道 Track 验收；与北方华创协同","验证延期、TEL 降价保份额"),
 ("万业企业","600641","离子注入","掺杂环节国产替代，估值低位","新机型订单；客户验收","订单不及预期、主业拖累"),
 ("富创精密","688409","零部件","零部件国产化 7.1%，交期紧张带来导入窗口","大客户份额；产能利用率","扩产慢、毛利率被原材料挤压"),
 ("安集科技","688019","CMP 抛光液","耗材属性，随产能利用率放大","钨/介电新品放量","价格战、客户自研替代"),
 ("鼎龙股份","300054","抛光垫","抛光垫国产主力，耗材复购","产能释放；新品验证","抛光垫单价下行"),
 ("中船特气","688146","电子特气","WF6/NF3 龙头，存储刻蚀刚需，资源管制受益","WF6 价格；出口份额","价格回落、客户去库存"),
 ("彤程新材","603650","光刻胶","ArF/KrF 胶平台，材料端最硬卡口之一","ArF 胶客户导入","验证慢于预期、树脂供应受限"),
]

def esc(s):
    return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

def node_card(n):
    who = " · ".join(f"{t['name']} {t['code']}" for t in n["tickers"][:3])
    more = f" +{len(n['tickers'])-3}" if len(n["tickers"])>3 else ""
    tags = " · ".join(n["tech"][:3])
    return f"""<button class="node" data-id="{n['id']}">
<div class="nh"><b>{esc(n['name'])}</b><span class="loc">{esc(n['loc'])}</span></div>
<p>{esc(n['role'].split('；')[0])}</p>
<div class="tags">{esc(tags)}</div>
<div class="who">{esc(who)}{more}</div>
</button>"""

def build():
    cols = ""
    for si,(sname,sdesc,cnt) in enumerate(STAGES):
        cards = "".join(node_card(n) for n in NODES if n["stage"]==si)
        cols += f"""<div class="col"><div class="colhead"><span>{si+1}</span><b>{sname}</b><em>{sdesc}</em></div>{cards}</div>"""
    routes = "\n".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td><span class='m m-{esc(c).split('/')[0]}'>{esc(c)}</span></td><td>{esc(d)}</td><td>{esc(e)}</td></tr>" for a,b,c,d,e in ROUTES)
    rows = "\n".join(
        f"<tr data-p='{p}' data-seg='{esc(stage)}'><td><b>{esc(name)}</b><br><span class='code'>{code}</span></td><td>{esc(seg)}</td><td>{esc(role)}</td><td>{esc(edge)}</td><td><span class='p0'>{p}</span></td></tr>"
        for name,code,seg,stage,role,edge,p in [(t['name'],t['code'],n['name'],STAGES[n['stage']][0],t['role'],t['edge'],t['prio']) for n in NODES for t in n['tickers']])
    picks = "\n".join(
        f"<tr><td><b>{esc(a)}</b><br><span class='code'>{b}</span></td><td>{esc(c)}</td><td>{esc(d)}</td><td>{esc(e)}</td><td>{esc(f)}</td></tr>"
        for a,b,c,d,e,f in PICKS)
    data = json.dumps({n["id"]: n for n in NODES}, ensure_ascii=False)
    all_codes = sorted({t['code'] for n in NODES for t in n['tickers']})
    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>半导体设备与材料 · 产业链图谱 | 工业地图</title>
<meta name="description" content="17 个环节、{len(all_codes)} 只标的、{len(ROUTES)} 条技术路线：半导体设备与材料的国产化位置、重难点与验证进展。">
<style>{CSS}
.deep-hero{{padding:52px 0 40px}}
.map{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:14px}}
.col{{background:#fff;border:1px solid #e3e8ef}}
.colhead{{padding:14px 14px 10px;border-bottom:1px solid #eef2f7;background:#fbfcfe}}
.colhead span{{font:600 11px/1 ui-monospace,Menlo,monospace;color:#b08a3e;margin-right:6px}}
.colhead b{{font-size:14px}}
.colhead em{{display:block;font-style:normal;font-size:11.5px;color:#7b8698;margin-top:4px;line-height:1.5}}
.node{{display:block;width:100%;text-align:left;background:#fff;border:0;border-bottom:1px solid #f0f3f8;padding:12px 14px;cursor:pointer;font-family:inherit}}
.node:hover{{background:#faf7ef}}
.node .nh{{display:flex;justify-content:space-between;align-items:baseline;gap:8px}}
.node .nh b{{font-size:14.5px}}
.node .loc{{font-size:11px;color:#8a6f34;background:#f8f1df;border:1px solid #eadfc4;padding:1px 6px;white-space:nowrap}}
.node p{{margin:5px 0 6px;font-size:12px;color:#5c6676;line-height:1.55}}
.node .tags{{font-size:11px;color:#3c4a5e;letter-spacing:.02em}}
.node .who{{margin-top:6px;font-size:11.5px;color:#8a6f34}}
.legend{{display:flex;gap:16px;flex-wrap:wrap;font-size:12px;color:#6b7688;margin-top:10px}}
.legend i{{display:inline-block;width:8px;height:8px;background:#b08a3e;margin-right:6px}}
#drawer{{position:fixed;top:0;right:0;bottom:0;width:min(560px,94vw);background:#fff;border-left:1px solid #dfe5ee;box-shadow:-16px 0 40px rgba(16,24,40,.14);transform:translateX(102%);transition:transform .22s ease;z-index:120;display:flex;flex-direction:column}}
#drawer.open{{transform:none}}
#drawer .dh{{padding:18px 22px 14px;border-bottom:1px solid #eef2f7;display:flex;justify-content:space-between;align-items:flex-start;gap:12px}}
#drawer .dh h3{{font-size:20px;margin:0}}
#drawer .dh .sub{{font-size:12px;color:#7b8698;margin-top:4px}}
#drawer .x{{border:1px solid #dfe5ee;background:#fff;width:30px;height:30px;cursor:pointer;font-size:16px;line-height:1}}
#drawer .dc{{padding:18px 22px 40px;overflow:auto}}
#drawer h4{{font-size:12px;letter-spacing:.12em;color:#8a6f34;margin:20px 0 8px;text-transform:uppercase}}
#drawer p{{font-size:13px;line-height:1.75;color:#3c4654}}
#drawer ul{{margin:0;padding-left:18px}}
#drawer li{{font-size:13px;line-height:1.7;color:#3c4654;margin-bottom:4px}}
#drawer table{{width:100%;border-collapse:collapse;font-size:12px}}
#drawer th{{text-align:left;background:#f5f7fb;color:#5c6676;font-weight:600;padding:6px 8px;border-bottom:1px solid #e3e8ef}}
#drawer td{{padding:7px 8px;border-bottom:1px solid #eef2f7;vertical-align:top;line-height:1.55}}
#drawer td b{{display:block}}
#drawer td:first-child{{white-space:nowrap;width:78px}}
#drawer td .pr{{color:#8a6f34;font-size:11px}}
.drawer-mask{{position:fixed;inset:0;background:rgba(16,24,40,.28);opacity:0;pointer-events:none;transition:opacity .2s;z-index:110}}
.drawer-mask.open{{opacity:1;pointer-events:auto}}
.filters{{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}}
.filters button{{border:1px solid #dfe5ee;background:#fff;padding:6px 12px;font-size:12px;cursor:pointer;font-family:inherit;color:#3c4654}}
.filters button.on{{background:#12233b;color:#fff;border-color:#12233b}}
.tbl td b{{font-size:13px}}
.code{{font:11px ui-monospace,Menlo,monospace;color:#8a6f34}}
@media(max-width:900px){{.map{{grid-template-columns:1fr 1fr}}}}
@media(max-width:620px){{.map{{grid-template-columns:1fr}}}}
</style></head>
<body>
<nav class="snav"><a class="brand" href="../../index.html">工业地图</a><span class="sep">/</span><span>半导体设备与材料</span><span class="sp"></span><a href="../../index.html">全部产业链</a><a href="../../reports/">每日报告</a><span class="sep">|</span><a href="../../versions/">历史版本</a></nav>

<header class="hero deep-hero"><div class="wrap">
<div class="kicker">政策主线 · Chain 02 · 已深研</div>
<h1>半导体设备与材料</h1>
<p class="tagline">国产替代的主战场：刻蚀、薄膜、清洗、CMP 已跑通，光刻、量检测、涂胶显影仍是空白。图里看位置，抽屉里看票和进展。</p>
<div class="meta-row">
<span class="badge solid">已深研</span><span class="badge">17 个环节</span><span class="badge">{len(all_codes)} 只标的</span><span class="badge">{len(ROUTES)} 条路线</span><span class="badge">数据口径 2026-12-01</span>
</div></div></header>

<main class="wrap main">
<section class="block">
<h2>一、产业链地图</h2>
<div class="sub">从左到右是工艺顺序；点任一节点，右侧抽屉会展开该环节的技术分支、重难点和全部标的。</div>
<div class="legend"><span><i></i>节点名旁的百分比＝该环节占晶圆厂设备投资比，标签＝国产化率</span><span>代码仅用于定位，不代表推荐</span></div>
<div class="map">{cols}</div>
</section>

<section class="block">
<h2>二、技术路线对照</h2>
<div class="sub">同一环节的不同路线，决定谁吃到下一段增量；成熟度按“量产 / 导入 / 验证 / 研发”划分。</div>
<table class="tbl"><thead><tr><th>环节</th><th>技术路线</th><th>成熟度</th><th>国内玩家</th><th>关键指标</th></tr></thead><tbody>{routes}</tbody></table>
</section>

<section class="block">
<h2>三、标的清单</h2>
<div class="sub">按环节与优先级筛选；P0＝当前验证最靠前、订单可追踪，P1＝弹性或材料耗材属性。</div>
<div class="filters" id="filters"><button class="on" data-f="all">全部</button><button data-f="P0">P0</button><button data-f="P1">P1</button><button data-f="设备">设备</button><button data-f="材料">材料</button><button data-f="封装">封装</button><button data-f="零部件">零部件</button></div>
<table class="tbl"><thead><tr><th>标的</th><th>环节</th><th>环节内角色</th><th>优势 / 最新进展</th><th>优先级</th></tr></thead><tbody id="trows">{rows}</tbody></table>
</section>

<section class="block">
<h2>四、从图里选标的：现在看谁、看什么信号</h2>
<div class="sub">先用“环节位置”筛掉没有产业逻辑的票，再用“验证状态 + 订单”排优先级；估值另行核对，本页不给定目标价。</div>
<table class="tbl picks"><thead><tr><th>标的</th><th>位置</th><th>为什么现在看</th><th>验证信号</th><th>证伪条件</th></tr></thead><tbody>{picks}</tbody></table>
<div class="note">读法：P0 里优先看“订单/验收”能按季度验证的平台型公司；P1 里优先看“国产化率最低、验证刚开始”的环节（涂胶显影、量检测、零部件）。材料端看价格与客户库存，设备端看在手订单与毛利率，二者不要混在一起比较。</div>
</section>

<section class="block">
<h2>五、三个可证伪指标</h2>
<ul class="facts">
<li><i></i><div>存储扩产：长鑫 2026 年月产能增量 5—6 万片、长江存储三期 2026H2 量产，对应设备采购数百亿元；若扩产延期，设备订单预期同步下修。</div></li>
<li><i></i><div>国产化率：订单口径 2026 年超 40%（中信建投），但光刻 &lt;1%、量检测约 10%、涂胶显影约 6%；若这些环节的验证节点继续后移，“替代空间”只是故事。</div></li>
<li><i></i><div>零部件交期：当前腔体、阀件、射频电源交期拉长，若 2027 年缓解而国产导入未完成，设备厂毛利率与交付会同时受压。</div></li>
</ul>
</section>

<div class="note" style="margin-top:26px">数据与口径：国产化率来自伯恩斯坦 2026-07 研报（经媒体转引），订单口径来自中信建投 2026-11；公司数据来自 2026Q1/Q3 财报、投资者关系记录与官网新品发布（2026-03 至 2026-11）。页面只做产业位置与验证状态，不含估值结论，不构成投资建议。</div>
</main>

<div class="drawer-mask" id="mask"></div>
<aside id="drawer"><div class="dh"><div><h3 id="dname"></h3><div class="sub" id="dsub"></div></div><button class="x" id="dclose">×</button></div><div class="dc" id="dbody"></div></aside>

<footer class="footer"><div class="wrap">工业地图 · 半导体设备与材料 · 版本 v2026.12.01 · <a href="../../versions/">历史版本</a> · 数据 2026-12-01</div></footer>
<script>
const NODES={data};
const drawer=document.getElementById('drawer'),mask=document.getElementById('mask');
function openNode(id){{
  const n=NODES[id]; if(!n) return;
  document.getElementById('dname').textContent=n.name;
  document.getElementById('dsub').textContent=n.loc+' · 设备投资占比 '+n.value;
  const rows=n.tickers.map(t=>`<tr><td><b>${{t.name}}</b><span class="code">${{t.code}}</span></td><td>${{t.role}}</td><td>${{t.edge}}<br><span class="pr">${{t.prog}}</span></td><td>${{t.prio}}</td></tr>`).join('');
  document.getElementById('dbody').innerHTML=`
    <h4>环节位置</h4><p>${{n.role}}</p>
    <h4>技术分支</h4><ul>${{n.tech.map(x=>`<li>${{x}}</li>`).join('')}}</ul>
    <h4>重难点</h4><ul>${{n.hard.map(x=>`<li>${{x}}</li>`).join('')}}</ul>
    <h4>标的与进展</h4><table><thead><tr><th>标的</th><th>角色</th><th>优势 / 进展</th><th>P</th></tr></thead><tbody>${{rows}}</tbody></table>
    <h4>跟踪指标</h4><ul>${{n.metrics.map(x=>`<li>${{x}}</li>`).join('')}}</ul>`;
  drawer.classList.add('open');mask.classList.add('open');
}}
document.querySelectorAll('.node').forEach(b=>b.addEventListener('click',()=>{{openNode(b.dataset.id);history.replaceState(null,'','#'+b.dataset.id);}}));
const _h=location.hash.slice(1); if(_h) openNode(_h);
function closeD(){{drawer.classList.remove('open');mask.classList.remove('open');}}
document.getElementById('dclose').onclick=closeD;mask.onclick=closeD;
document.addEventListener('keydown',e=>{{if(e.key==='Escape')closeD();}});
const rows=[...document.querySelectorAll('#trows tr')];
document.querySelectorAll('#filters button').forEach(btn=>btn.onclick=()=>{{
  document.querySelectorAll('#filters button').forEach(b=>b.classList.remove('on'));
  btn.classList.add('on');
  const f=btn.dataset.f;
  rows.forEach(r=>{{
    const seg=r.dataset.seg, p=r.dataset.p;
    let ok = f==='all' || p===f || seg.indexOf(f)>=0;
    r.style.display=ok?'':'none';
  }});
}});
</script>
</body></html>"""
    d=os.path.join(ROOT,"chains","semiconductor-equipment")
    os.makedirs(d,exist_ok=True)
    io.open(os.path.join(d,"index.html"),"w",encoding="utf-8").write(html)
    print("semi page:",len(html),"bytes; tickers:",len(all_codes),"nodes:",len(NODES),"routes:",len(ROUTES))

if __name__=="__main__":
    build()
