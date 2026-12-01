#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量生成 10 条产业链的完整图谱页 + 全站标的清单页（/picks/）。
口径 2026-12-01：节点位置、技术分支、重难点、标的角色与验证信号；估值只给定性位置，需以最新财报核对。
"""
import io, sys, json, os
from build_site import CSS, ROOT, esc
VER = next((a.split("=",1)[1] for a in sys.argv[1:] if a.startswith("--version=")), sys.argv[1] if len(sys.argv)>1 and not sys.argv[1].startswith("-") else "v2026.12.01-3")

def T(name, code, role, edge, verdict="跟踪", signal="", kill=""):
    return dict(name=name, code=code, role=role, edge=edge, verdict=verdict, signal=signal, kill=kill)

def N(name, role, loc, tech, hard, tickers):
    if isinstance(tech, str):
        tech = [x.strip() for x in tech.split("/") if x.strip()]
    return dict(name=name, role=role, loc=loc, tech=tech, hard=hard, tickers=tickers)

CHAINS = [
dict(slug="ai-computing", name="AI 算力与光模块", group="AI 与技术革命", stage="高位景气 · 成交额集中",
 tagline="海外云厂 Capex 上修叠加 1.6T 放量，算力链仍是全市场成交额的重心；买点取决于 Capex 与良率，而不是热度。",
 facts=["2026 年上半年 CPO 板块 +91.98%、PCB +76.60%、液冷服务器 +32.42%（财联社年中盘点）。",
        "中际旭创以 2.83 万亿元成交额居全市场第一，新易盛 2.45 万亿元次之，算力链占据万亿成交榜多数席位。",
        "800G 订单饱满、1.6T 开启批量交付，北美云厂 Capex 上修是核心驱动，但板块已处高位。"],
 stages=["光互连", "算力硬件", "配套/基础设施"],
 nodes=[
  N("光模块","800G/1.6T 光模块与光引擎，决定带宽与功耗。","核心","800G / 1.6T / 硅光 / CPO / LPO",
    ["1.6T 良率与功耗：光引擎耦合、散热决定放量节奏。","CPO 封装精度与可维护性，产业链尚未定型。"],
    [T("中际旭创","300308","光模块龙头","全球份额第一，1.6T 批量交付、硅光自研","重点","1.6T 出货占比与毛利率；云厂 Capex 指引","Capex 下修、1.6T 价格或良率不及预期"),
     T("新易盛","300502","光模块弹性","800G/1.6T 放量，成本与交付能力强","重点","季度出货与毛利率","份额被挤压、价格战"),
     T("天孚通信","300394","光器件平台","光引擎/无源器件配套，受益 1.6T","跟踪","光引擎配套订单","客户认证不及预期")]),
  N("光芯片/光引擎","激光器、探测器与光引擎，决定光源供给。","卡口","DFB/EML / 硅光 / 薄膜铌酸锂",
    ["高速 EML 与硅光良率，国产供给仍紧。","薄膜铌酸锂调制器工程化。"],
    [T("源杰科技","688498","光芯片","高速激光器芯片，国产替代","跟踪","EML 出货与客户认证","良率与价格"),
     T("仕佳光子","688313","光芯片/器件","PLC 分路器与光芯片","观察","新品导入","—")]),
  N("AI 服务器/ODM","GPU 服务器整机与代工，交付能力决定收入确认。","核心","8 卡整机 / 液冷 / 高速互联",
    ["GPU 供给与整机交付节奏。","高速互联与散热设计。"],
    [T("工业富联","601138","AI 服务器 ODM","全球 AI 服务器代工主力，客户绑定深","重点","AI 服务器收入占比与交付","GPU 供给受限、订单转移"),
     T("浪潮信息","000977","服务器整机","国内 AI 服务器份额领先","跟踪","订单与毛利率","价格战")]),
  N("算力芯片","GPU/DCU/推理芯片，决定算力供给上限。","战略","GPU / DCU / ASIC / 推理",
    ["先进制程与 HBM 供给受限。","软件生态与互联。"],
    [T("寒武纪","688256","AI 芯片","国产训练/推理芯片，收入弹性大","跟踪","订单与流片进展","供应链受限、估值透支"),
     T("海光信息","688041","CPU/DCU","国产算力平台，信创+AI","跟踪","DCU 出货","制程限制")]),
  N("交换机/网络","高速交换机与光互连，决定集群效率。","配套","800G 交换机 / 光互连 / 以太网",
    ["高速 SerDes 与交换芯片。","集群网络调优。"],
    [T("中兴通讯","000063","网络设备","交换机与服务器，算力网络","观察","运营商/云厂订单","—"),
     T("紫光股份","000938","交换机","新华三网络设备","观察","AI 网络订单","—")]),
  N("PCB/载板","高多层板、HDI 与载板，AI 服务器主板价值量提升。","核心","高多层 / HDI / 高频高速 / 载板",
    ["高多层产能与良率。","高频高速板材供给。"],
    [T("沪电股份","002463","AI PCB","高多层板龙头，AI 服务器/交换机主板","重点","AI PCB 收入占比与毛利","扩产不及预期、价格竞争"),
     T("胜宏科技","300476","HDI/高多层","HDI 与高多层产能，AI 加速卡","跟踪","产能释放与客户","良率爬坡")]),
  N("液冷/电源","冷板、CDU 与电源，功率密度上升后的刚需。","配套","冷板 / CDU / 高压直流",
    ["漏液与可靠性。","高功率电源效率。"],
    [T("英维克","002837","液冷温控","数据中心温控与液冷，客户覆盖广","跟踪","液冷订单占比","竞争加剧"),
     T("麦格米特","002851","电源","服务器电源与高压直流","观察","电源订单","—")]),
 ],
 routes=[("光互连","800G","量产","中际旭创、新易盛","出货/毛利"),
         ("光互连","1.6T","量产导入","中际旭创、新易盛、天孚","良率/功耗"),
         ("光互连","硅光","导入","中际旭创","集成度/成本"),
         ("光互连","CPO","研发/导入","产业链未定型","封装精度/可维护"),
         ("硬件","AI 服务器 ODM","量产","工业富联、浪潮","交付/毛利"),
         ("硬件","高多层 PCB","量产","沪电、胜宏","层数/良率"),
         ("硬件","液冷","导入","英维克","PUE/可靠性"),
         ("芯片","GPU/DCU","量产/受限","寒武纪、海光","算力/生态")],
 picks=["优先中际旭创（1.6T 龙头，能按季度验证出货与毛利）","沪电股份做 PCB 弹性；新易盛为同环节替代","不追高：板块 2026H1 已大涨，Capex 指引下修是第一证伪信号"],
 metrics=["北美四大云厂季度 Capex 与指引","800G/1.6T 月度出货与价格","AI 服务器交付量与 GPU 供给"]),

dict(slug="humanoid-robotics", name="人形机器人与具身智能", group="AI 与技术革命", stage="主题发酵 · 量产前夜",
 tagline="从样机走向量产，卡点不在整机，而在执行器、减速器的一致性与成本；订单能见度低于算力链。",
 facts=["高盛把 2026 年全球出货预测上调至 7.5 万台，2030 年约 89 万台、2035 年约 650 万台。",
        "摩根士丹利把 2026 年中国出货由 2.8 万台上调至 5 万台，2030 年 44.6 万台。",
        "2026 年前 5 月行业收入同比 +22.4%，本体与整机 +30.1%，绝对规模仍在百亿元量级。"],
 stages=["本体/整机", "核心零部件", "具身智能"],
 nodes=[
  N("人形机器人本体","双足/轮式整机，决定场景与负载。","主题","双足 / 轮式 / 工业协作",
    ["成本与可靠性，量产一致性。","场景定义不清，订单碎片化。"],
    [T("拓斯达","300607","工业机器人/本体","运动控制与整机能力","观察","订单","—"),
     T("埃斯顿","002747","工业机器人","国产工业机器人龙头，向人形延伸","观察","出货","—")]),
  N("执行器/丝杠","关节总成、行星滚柱丝杠，价值量最高的零部件。","核心","旋转执行器 / 直线执行器 / 丝杠",
    ["行星滚柱丝杠精度与寿命。","批量一致性与成本。"],
    [T("三花智控","002050","执行器总成","热管理龙头切入机器人执行器，客户绑定强","重点","执行器定点与量产订单","定点延迟、客户变更"),
     T("拓普集团","601689","直线执行器","汽车Tier1平台，丝杠+执行器一体化","重点","机器人业务收入确认","量产不及预期")]),
  N("减速器","谐波/RV 减速器，决定关节精度与寿命。","核心","谐波 / RV / 行星",
    ["柔轮材料与加工精度。","寿命与背隙。"],
    [T("绿的谐波","688017","谐波减速器","国产谐波龙头，机器人关节核心","跟踪","订单与产能","估值高、价格竞争"),
     T("双环传动","002472","RV/谐波","齿轮平台，RV 减速器","跟踪","机器人订单","—")]),
  N("电机/编码器","无框力矩电机与编码器，决定力矩密度。","配套","无框力矩 / 空心杯 / 编码器",
    ["力矩密度与散热。","编码器精度。"],
    [T("鸣志电器","603728","步进/无框电机","运动控制，空心杯电机","跟踪","机器人电机订单","—"),
     T("雷赛智能","002979","运动控制","控制器与电机","观察","订单","—")]),
  N("灵巧手/传感器","触觉、力控与灵巧手，决定操作能力。","导入","触觉 / 六维力 / 灵巧手",
    ["多指协调与耐久。","传感器标定与成本。"],
    [T("柯力传感","603662","力传感器","六维力/称重传感器","跟踪","机器人传感器订单","—"),
     T("汉威科技","300007","柔性传感","柔性触觉传感","观察","—","—")]),
  N("具身智能","VLA 模型与芯片，决定泛化能力。","早期","VLA / 仿真 / 边缘算力",
    ["数据闭环与泛化。","端侧算力与功耗。"],
    [T("科大讯飞","002230","AI 平台","具身智能算法与语音","观察","模型进展","—")]),
 ],
 routes=[("本体","双足/轮式","样机/小批量","拓斯达、埃斯顿","成本/可靠性"),
         ("执行器","行星滚柱丝杠","导入","拓普、三花","精度/寿命"),
         ("执行器","谐波减速器","量产","绿的谐波、双环","背隙/寿命"),
         ("执行器","无框力矩电机","导入","鸣志、雷赛","力矩密度"),
         ("感知","六维力/触觉","导入","柯力、汉威","精度/成本"),
         ("智能","VLA 大模型","研发","科大讯飞等","泛化/数据")],
 picks=["优先三花智控、拓普集团：执行器总成价值量最高、订单可验证","绿的谐波跟踪，估值与份额要同时看","整机厂商订单碎片化，暂不作为主线"],
 metrics=["头部整机厂月度出货/订单","执行器定点与量产节点","零部件价格年降幅度"]),

dict(slug="advanced-display", name="新型显示与玻璃基板", group="AI 与技术革命", stage="主升 · 2026H1 +106.66%",
 tagline="玻璃基板是先进封装与显示的交叉点；面板周期弱复苏，弹性在基板与设备，不在传统面板。",
 facts=["2026 年上半年玻璃基板板块 +106.66%、面板产业链整体跑赢大盘（财联社年中盘点）。",
        "玻璃基板从显示向先进封装（TGV、RDL）延伸，沃格光电、京东方A 是 A 股主要映射。",
        "Micro LED 与 OLED 材料仍在早期，量产节点决定主题能否变成业绩。"],
 stages=["基板/材料", "面板/模组", "设备/封装"],
 nodes=[
  N("玻璃基板","TGV 玻璃通孔与载板，先进封装的新底座。","主题","TGV / 玻璃载板 / 高强度玻璃",
    ["激光钻孔与金属化良率。","大尺寸翘曲与应力。"],
    [T("沃格光电","603773","玻璃基板","TGV 玻璃基板与显示精加工，A 股主要映射","重点","TGV 客户验证与订单","验证失败、主题退潮"),
     T("凯盛科技","600552","显示材料","超薄玻璃与盖板玻璃","跟踪","UTG 订单","—")]),
  N("面板/模组","LCD/OLED 面板，周期与稼动率决定盈利。","核心","LCD / OLED / Mini LED",
    ["面板价格与稼动率。","OLED 良率。"],
    [T("京东方A","000725","面板龙头","LCD/OLED 双龙头，产能与客户","重点","面板价格与 OLED 出货","价格下行、资本开支"),
     T("TCL科技","000100","面板","大尺寸 LCD 与印刷 OLED","跟踪","稼动率","—")]),
  N("OLED 材料","发光材料与传输材料，决定寿命与色域。","材料","发光层 / 传输层 / 蓝光材料",
    ["蓝光寿命与效率。","材料纯度。"],
    [T("莱特光电","688150","OLED 材料","OLED 终端材料，国产替代","跟踪","客户导入","—")]),
  N("Micro LED","巨量转移与芯片，下一代显示路线。","早期","巨量转移 / 红光芯片",
    ["转移良率与修复。","成本。"],
    [T("三安光电","600703","LED 芯片","化合物半导体与 Micro LED","跟踪","Micro LED 进度","—")]),
  N("显示设备","检测、贴合与封装设备。","配套","检测 / 贴合 / 激光",
    ["大尺寸精度。","与面板厂绑定。"],
    [T("精测电子","300567","显示检测","显示检测设备，向半导体延伸","跟踪","订单","—")]),
 ],
 routes=[("基板","TGV 玻璃通孔","导入","沃格光电","孔径/良率"),
         ("基板","玻璃载板","研发/导入","沃格、凯盛","翘曲/金属化"),
         ("面板","LCD","量产","京东方、TCL科技","价格/稼动率"),
         ("面板","OLED","量产","京东方、TCL科技","良率/寿命"),
         ("显示","Micro LED","研发","三安光电","转移良率"),
         ("材料","OLED 终端材料","导入","莱特光电","寿命/色域")],
 picks=["优先沃格光电：玻璃基板纯度最高的 A 股映射，但必须等 TGV 客户验证","京东方A 作为面板确定性底仓，看价格与 OLED 出货","Micro LED 只跟踪，不提前交易"],
 metrics=["面板价格与稼动率","TGV 客户验证/订单","Micro LED 量产节点"]),

dict(slug="solid-state-battery", name="固态电池", group="供需与资源", stage="主题退潮 · 工程化早期",
 tagline="半固态已装车，全固态仍在工程化深水区；主题热度已回落，接下来只看装车与中试数据。",
 facts=["2025 年半固态装车约 31.7GWh、占比约 4%；全固态仍处中试/工程化阶段。",
        "宁德时代硫化物路线目标 500Wh/kg，规划 2027 年小批量；国轩“金石”400Wh/kg 中试线建成。",
        "行业节奏普遍指向 2027 年小批量、2030 年规模化；固态电池指数 2026-11-26 较年内高点跌超七成。"],
 stages=["材料", "电芯", "装备"],
 nodes=[
  N("硫化物电解质","离子电导率最高的路线，但空气敏感、成本高。","卡口","硫化物 / 氧化物 / 聚合物",
    ["硫化氢释放与生产安全。","界面稳定性与成本。"],
    [T("当升科技","300073","正极/电解质","高镍正极与固态材料布局","跟踪","中试线与客户验证","—"),
     T("容百科技","688005","正极","高镍/固态正极","观察","—","—")]),
  N("锂金属负极","高比能的关键，枝晶与循环寿命是难点。","卡口","锂金属 / 硅碳",
    ["枝晶与安全。","界面与循环。"],
    [T("璞泰来","603659","负极/设备","硅碳负极与涂覆","跟踪","硅碳出货","—")]),
  N("固态电芯","半固态/全固态电芯，决定装车节奏。","核心","半固态 / 全固态 / 硫化物",
    ["量产良率与成本。","循环寿命与快充。"],
    [T("宁德时代","300750","电芯龙头","硫化物全固态 500Wh/kg 目标，2027 小批量","重点","中试线/装车节点","进度延期、成本失控"),
     T("亿纬锂能","300014","电芯","半固态与圆柱，客户多元","跟踪","装车/订单","—"),
     T("国轩高科","002074","电芯","“金石”400Wh/kg 中试线建成","跟踪","中试数据","—")]),
  N("固态装备","等静压、干法电极与封装设备。","配套","等静压 / 干法电极 / 叠片",
    ["等静压均匀性。","干法电极良率。"],
    [T("先导智能","300450","锂电设备","整线设备龙头，固态产线配套","跟踪","固态设备订单","—"),
     T("利元亨","688499","锂电设备","叠片/装配设备","观察","—","—")]),
 ],
 routes=[("电解质","硫化物","中试","宁德、当升","电导率/安全"),
         ("电解质","氧化物","中试/导入","当升等","界面/成本"),
         ("负极","锂金属","研发","璞泰来等","枝晶/循环"),
         ("负极","硅碳","导入","璞泰来","膨胀/寿命"),
         ("电芯","半固态","装车","宁德、亿纬、国轩","能量密度/成本"),
         ("装备","等静压/干法","研发/导入","先导智能","良率/产能")],
 picks=["优先宁德时代：唯一有明确 2027 小批量时间表的龙头，跟踪中试与装车","亿纬锂能作为半固态弹性；国轩看中试数据","材料端波动大，等客户验证再跟"],
 metrics=["半固态装车量与车型","全固态中试线/装车节点","固态指数相对大盘的强弱"]),

dict(slug="rare-earth", name="稀土永磁与战略资源", group="供需与资源", stage="供给刚性 · 政策定价",
 tagline="供给受开采指标与出口管制约束，需求端看新能源车与机器人；价格是唯一可靠的信号。",
 facts=["2026-12-01 稀土板块涨停潮，北方稀土、盛和资源、中国稀土封板，资源端先动。",
        "“十五五”明确持续增强稀土、稀有金属、超硬材料等竞争优势，供给端管控常态化。",
        "需求端新能源车、风电、人形机器人共同拉动高性能钕铁硼，磁材企业受益于量价齐升。"],
 stages=["资源", "冶炼分离", "磁材"],
 nodes=[
  N("稀土矿","轻/中重稀土资源，配额与品位决定弹性。","核心","轻稀土 / 中重稀土",
    ["开采指标与环保约束。","中重稀土稀缺性。"],
    [T("北方稀土","600111","轻稀土龙头","白云鄂博资源，配额与冶炼一体化","重点","氧化镨钕价格、配额","价格回落、配额放松"),
     T("中国稀土","000831","中重稀土","中重稀土平台，资源稀缺","重点","指令性计划与价格","整合不及预期")]),
  N("冶炼分离","分离提纯与金属加工，决定成本与纯度。","配套","萃取分离 / 金属还原",
    ["环保与废液处理。","高纯氧化物。"],
    [T("盛和资源","600392","冶炼分离","稀土冶炼与海外资源","跟踪","分离产量与价格","—")]),
  N("永磁材料","钕铁硼磁材，机器人/车用电机核心。","核心","烧结钕铁硼 / 晶界扩散",
    ["重稀土用量与晶界扩散。","磁性能一致性。"],
    [T("金力永磁","300748","高性能磁材","车用/机器人磁材，客户覆盖广","重点","磁材出货与机器人订单","价格战、稀土成本"),
     T("中科三环","000970","磁材","烧结钕铁硼老牌龙头","跟踪","产能与订单","—")]),
  N("回收/加工","废料回收与磁组件，补充供给。","配套","回收 / 磁组件",
    ["回收纯度。","组件加工。"],
    [T("华宏科技","002645","回收设备","稀土回收与电梯部件","观察","—","—")]),
 ],
 routes=[("资源","轻稀土","量产","北方稀土","配额/价格"),
         ("资源","中重稀土","量产","中国稀土","稀缺性"),
         ("冶炼","萃取分离","量产","北方稀土、盛和","纯度/成本"),
         ("磁材","烧结钕铁硼","量产","金力、中科三环","磁能积/重稀土用量"),
         ("磁材","晶界扩散","导入","金力、中科三环","矫顽力/成本")],
 picks=["优先北方稀土：资源弹性最直接，价格与配额可跟踪","金力永磁：磁材端量价+机器人逻辑，需看订单","不追涨停：板块情绪先行，等价格与配额数据"],
 metrics=["氧化镨钕价格","开采/冶炼配额与出口管制","磁材企业订单与库存"]),

dict(slug="energy-storage", name="新型储能", group="政策主线", stage="政策落地 · 装机高增",
 tagline="容量电价与独立储能把收益模型跑通，装机高增；竞争在 PCS 与系统集成，价格战仍在。",
 facts=["“十五五”新型储能新增 1.6 亿千瓦，2030 年达 3 亿千瓦，独立储能 1.4 亿千瓦。",
        "2026H1 新型储能装机 1.53 亿千瓦/3.96 亿千瓦时，同比 +61%；独立储能占比 69.3%。",
        "114 号文明确容量电价机制，独立储能收益从“政策补贴”转向“容量+现货”。"],
 stages=["电芯", "PCS/系统", "项目/运营"],
 nodes=[
  N("储能电芯","大容量磷酸铁锂电芯，成本与循环决定 IRR。","核心","314Ah / 500Ah+ / 长循环",
    ["循环寿命与安全。","产能过剩与价格战。"],
    [T("宁德时代","300750","储能电芯","储能电芯龙头，海外大储客户","重点","储能出货与毛利","价格战、订单转移"),
     T("亿纬锂能","300014","储能电芯","大储电芯与系统","跟踪","出货","—"),
     T("鹏辉能源","300438","储能电芯","户储/大储电芯","观察","—","—")]),
  N("PCS/变流","储能变流器，决定效率与电网适配。","核心","集中式 / 组串式 / 构网型",
    ["构网型控制与电网适配。","效率与可靠性。"],
    [T("阳光电源","300274","PCS/系统","全球储能系统集成与 PCS 龙头","重点","大储订单与海外占比","价格战、海外政策"),
     T("德业股份","605117","户储 PCS","户储逆变器与储能一体机","跟踪","户储出货","—"),
     T("锦浪科技","300763","组串逆变器","组串式逆变器，储能延伸","观察","—","—")]),
  N("系统集成","电芯+PCS+BMS+温控，交付与安全是核心。","核心","集装箱 / 构网型 / 液冷",
    ["消防与热失控。","并网与调度。"],
    [T("海博思创","688411","系统集成","大储系统集成，独立储能项目","跟踪","订单与项目并网","—")]),
  N("温控/消防","液冷温控与消防，安全刚需。","配套","液冷 / 消防 / 除湿",
    ["热失控预警。","能耗。"],
    [T("英维克","002837","储能温控","储能液冷温控","跟踪","订单","—"),
     T("同飞股份","300990","温控","液冷温控设备","观察","—","—")]),
 ],
 routes=[("电芯","314Ah/500Ah+","量产","宁德、亿纬、鹏辉","循环/成本"),
         ("PCS","集中式/组串式","量产","阳光、德业、锦浪","效率/成本"),
         ("PCS","构网型","导入","阳光、海博","电网适配"),
         ("系统","液冷集装箱","量产","阳光、海博","安全/密度"),
         ("项目","独立储能","放量","海博、阳光","容量电价/IRR")],
 picks=["优先阳光电源：PCS+系统双龙头，海外大储与构网型可验证","宁德时代/亿纬锂能跟踪电芯价格与出货","独立储能项目收益看容量电价落地，不只看装机"],
 metrics=["国内独立储能招标/并网规模","储能电芯与 PCS 价格","容量电价/现货价差"]),

dict(slug="low-altitude", name="低空经济", group="政策主线", stage="政策破冰 · 适航验证",
 tagline="新民航法给制度底座，适航与订单决定谁能从主题变成收入；整机弹性最大，运营最稳。",
 facts=["新《民航法》2026-07-01 施行，设“发展促进”专章；民航局 2026-05 设低空安全司。",
        "动力提升航空器适航标准覆盖 9 座以下/5700kg 纯电 eVTOL，取证路径明确。",
        "时的科技 E20 计划 2027 年取证、订单超 1000 架；峰飞 5 吨级货运完成转换飞行。"],
 stages=["飞行器", "动力/飞控", "运营/基建"],
 nodes=[
  N("eVTOL 整机","载人/货运整机，适航取证是收入前提。","主题","多旋翼 / 复合翼 / 倾转旋翼",
    ["适航取证与安全性。","电池能量密度与航程。"],
    [T("万丰奥威","002085","通航整机","通航飞机与 eVTOL 布局，A 股主要映射","重点","适航/订单节点","取证延期、订单不及预期")]),
  N("无人机","工业/物流无人机，场景先落地。","配套","多旋翼 / 固定翼 / 复合翼",
    ["空域与运营许可。","载荷与续航。"],
    [T("纵横股份","688070","工业无人机","测绘/巡检无人机","跟踪","订单","—"),
     T("航天彩虹","002389","无人机","彩虹系列军贸/民用","观察","—","—")]),
  N("动力电池","高比能电池，决定航程与载荷。","卡口","半固态 / 高镍 / 凝聚态",
    ["能量密度与安全。","快充/循环。"],
    [T("宁德时代","300750","动力电池","凝聚态/高比能电池","跟踪","eVTOL 客户定点","—")]),
  N("飞控/导航","飞控、北斗与避障，决定可靠性。","配套","飞控 / 北斗 / 避障",
    ["冗余与适航。","城市复杂环境。"],
    [T("华测导航","300627","高精导航","北斗高精度定位","跟踪","低空订单","—"),
     T("北斗星通","002151","北斗芯片","导航芯片与终端","观察","—","—")]),
  N("空管/雷达","低空监视与空管系统，基建先行。","配套","雷达 / ADS-B / 空管平台",
    ["低空探测与反制。","多目标管理。"],
    [T("国睿科技","600562","空管雷达","空管与雷达系统","跟踪","低空项目","—"),
     T("四创电子","600990","雷达","气象/空管雷达","观察","—","—")]),
  N("运营/基建","通航运营、起降点与保障。","运营","通航运营 / 起降点 / MRO",
    ["起降点与空域。","运营资质。"],
    [T("中信海直","000099","通航运营","海上石油通航龙头，低空运营","跟踪","低空业务增量","—")]),
 ],
 routes=[("整机","多旋翼/复合翼","样机/取证","万丰奥威、时的（未上市）","适航/航程"),
         ("整机","倾转旋翼","研发","时的等","控制/安全"),
         ("动力","高比能/半固态","研发/导入","宁德时代","能量密度"),
         ("飞控","北斗/避障","导入","华测、北斗星通","可靠性"),
         ("空管","低空雷达/ADS-B","导入","国睿、四创","探测/组网"),
         ("运营","通航/起降点","运营","中信海直","利用率/资质")],
 picks=["优先万丰奥威：整机映射最直接，但必须等适航与订单","中信海直提供运营端现金流，弹性小","电池/飞控是隐性瓶颈，跟踪定点"],
 metrics=["eVTOL 适航取证节点","低空订单/交付架数","起降点与空域开放进度"]),

dict(slug="commercial-space", name="商业航天与卫星互联网", group="政策主线", stage="组网加速 · 发射验证",
 tagline="火箭复用与卫星组网是两条主线；A 股映射集中在卫星总体、载荷与地面终端，发射服务仍未上市。",
 facts=["2026-07 引力一号遥四首次远海发射，9 颗卫星入轨，海上发射与快速响应能力验证。",
        "卫星互联网组网加速，低轨星座与手机直连是需求端主线。",
        "“十五五”将航空航天列为新兴支柱产业，商业火箭/卫星从技术验证转向规模化。"],
 stages=["火箭/发射", "卫星/载荷", "地面/应用"],
 nodes=[
  N("火箭/发射","运载火箭与复用技术，决定发射成本。","卡口","固体 / 液体 / 可复用",
    ["复用与发动机可靠性。","发射工位与频次。"],
    [T("航天电子","600879","火箭配套","航天电子配套，测控与惯导","跟踪","发射配套订单","—")]),
  N("卫星制造","卫星总体、平台与批产，组网的前提。","核心","通信卫星 / 遥感 / 批产",
    ["批产成本与一致性。","载荷能力。"],
    [T("中国卫星","600118","卫星总体","小卫星总体与批产","重点","组网订单与交付","组网延期"),
     T("上海沪工","603131","卫星/装备","卫星结构与焊接","观察","—","—")]),
  N("载荷/相控阵","通信载荷、相控阵与星间链路。","核心","相控阵 / 星间激光 / 载荷",
    ["相控阵成本与效率。","星间链路。"],
    [T("铖昌科技","001270","相控阵芯片","T/R 芯片，卫星/雷达","重点","星载订单","订单波动"),
     T("航天电子","600879","测控/载荷","测控通信与载荷配套","跟踪","—","—")]),
  N("地面终端","卫星终端、手机直连与地面站。","配套","终端 / 地面站 / 直连",
    ["终端成本与功耗。","地面站组网。"],
    [T("海格通信","002465","卫星通信终端","北斗/卫星通信终端","跟踪","终端订单","—"),
     T("华力创通","300045","卫星终端","卫星通信基带/终端","观察","—","—")]),
 ],
 routes=[("发射","固体火箭","量产","航天电子配套","成本/频次"),
         ("发射","可复用液体火箭","研发","蓝箭等（未上市）","复用/发动机"),
         ("卫星","通信卫星批产","导入","中国卫星","成本/一致性"),
         ("载荷","相控阵","量产/导入","铖昌科技","成本/效率"),
         ("应用","手机直连","研发/导入","海格、华力创通","链路/终端"),
         ("应用","地面站","建设","海格等","覆盖/成本")],
 picks=["优先中国卫星：卫星总体与批产，组网订单可跟踪","铖昌科技做相控阵弹性，订单波动大","火箭标的稀缺，航天电子只作配套跟踪"],
 metrics=["年度发射次数与成功率","低轨星座组网卫星数量","卫星终端/直连订单"]),

dict(slug="innovative-drugs", name="创新药", group="政策主线", stage="BD 出海 · 价值重估",
 tagline="BD 出海从偶发事件变成系统性能力，首付与总包双升；看临床数据与授权，不看板块情绪。",
 facts=["2026H1 中国创新药 BD 81 笔、约 1100 亿美元，达 2025 全年 80%；前三季对外授权约 1300 亿美元。",
        "恒瑞-BMS 152 亿美元、石药-AZ 185 亿美元，首付与总包同步抬升。",
        "平均首付 0.6 亿美元（+38%）、平均总包 10.6 亿美元（+22%），出海质量改善。"],
 stages=["发现/临床", "BD/出海", "商业化"],
 nodes=[
  N("大分子/ADC","抗体、ADC 与双抗，出海主力。","核心","ADC / 双抗 / 单抗",
    ["临床数据与差异化。","ADC 毒性/疗效平衡。"],
    [T("恒瑞医药","600276","创新药平台","ADC/双抗管线，BD 与商业化双轮","重点","新 BD 首付/III 期数据","临床失败、BD 放缓"),
     T("百济神州","688235","肿瘤药","BTK/PD-1 全球化商业化","跟踪","海外收入/临床","—"),
     T("百利天恒","688506","ADC","ADC 管线，BD 预期","跟踪","临床数据","—")]),
  N("小分子","靶向小分子与慢病，现金流基础。","配套","靶向 / 慢病 / CNS",
    ["专利悬崖。","临床成功率。"],
    [T("贝达药业","300558","靶向药","肺癌靶向药","观察","—","—")]),
  N("CXO","研发/生产外包，受益出海与产能。","配套","CRO / CDMO / 产能",
    ["地缘政策。","产能利用率。"],
    [T("药明康德","603259","CXO","全球 CRO/CDMO 龙头","跟踪","订单与产能","地缘政策"),
     T("凯莱英","002821","CDMO","小分子 CDMO","观察","—","—")]),
  N("商业化/渠道","入院、放量与医保，决定收入兑现。","配套","医保 / 入院 / 放量",
    ["医保谈判降价。","入院进度。"],
    [T("恒瑞医药","600276","商业化","国内入院与学术推广能力强","重点","新品放量","—")]),
 ],
 routes=[("大分子","ADC","临床/BD","恒瑞、百利天恒","疗效/安全性"),
         ("大分子","双抗","临床/BD","恒瑞、百济","疗效/工艺"),
         ("小分子","靶向","商业化","贝达等","专利/竞争"),
         ("出海","License-out","放量","恒瑞、石药","首付/总包"),
         ("外包","CRO/CDMO","量产服务","药明、凯莱英","订单/产能")],
 picks=["优先恒瑞医药：BD 与商业化双轮，首付/里程碑可验证","百利天恒做 ADC 弹性，等临床数据","CXO 受地缘政策扰动，只跟踪订单"],
 metrics=["月度/季度 BD 首付与总包","III 期数据读出","医保谈判与新品入院"]),

dict(slug="fusion", name="可控核聚变", group="未来产业", stage="工程验证 · 主题为主",
 tagline="BEST/CFETR 推进，二级市场先交易超导与部件；订单能见度低，仓位应低于其他链。",
 facts=["“十五五”把氢能和核聚变能列入未来产业，要求构建未来产业全链条培育体系。",
        "2026 年 7 月 ITER 装置建设进展顺利；海外聚变公司完成纳斯达克上市，全球融资热度上行。",
        "国内 BEST、CFETR 等装置推进，超导带材与第一壁材料是先行受益环节。"],
 stages=["材料", "部件", "工程"],
 nodes=[
  N("超导材料","高温/低温超导带材与磁体，装置成本核心。","卡口","YBCO 带材 / 低温超导",
    ["带材长度与一致性。","强磁场下性能。"],
    [T("西部超导","688122","低温超导","NbTi/Nb3Sn 超导线材，ITER 供应","重点","聚变订单/带材出货","项目延期"),
     T("联创光电","600363","高温超导","高温超导磁体与应用","重点","磁体订单","主题退潮"),
     T("永鼎股份","600105","超导带材","高温超导带材","观察","—","—")]),
  N("真空/偏滤器","真空室、偏滤器与包层，第一壁核心。","核心","偏滤器 / 真空室 / 包层",
    ["高热流与材料。","真空密封。"],
    [T("国光电气","688776","聚变部件","偏滤器/真空部件，聚变装置配套","重点","ITER/BEST 订单","订单不及预期")]),
  N("第一壁材料","钨铜/低活化钢，抗热冲击。","材料","钨铜 / 低活化钢 / 碳纤维",
    ["热负荷与寿命。","中子辐照。"],
    [T("安泰科技","000969","钨/第一壁","钨钼材料与第一壁","跟踪","聚变材料订单","—")]),
  N("电源/工程","脉冲电源、超导磁体电源与工程总包。","配套","脉冲电源 / 工程总包",
    ["电源精度。","工程管理。"],
    [T("英杰电气","300820","特种电源","脉冲/射频电源","观察","—","—"),
     T("中国核建","601611","工程总包","核工程建造","观察","—","—")]),
 ],
 routes=[("材料","低温超导","量产","西部超导","临界电流/长度"),
         ("材料","高温超导 YBCO","导入","联创、永鼎","带材/磁体"),
         ("部件","偏滤器","研制","国光电气","热流/密封"),
         ("部件","包层/第一壁","研制","安泰科技","抗热冲击"),
         ("工程","BEST/CFETR","建设","中核系","节点/预算")],
 picks=["优先西部超导：材料确定性最高，ITER/BEST 订单可查","国光电气做部件弹性；联创光电波动大","本链仍是主题，建议仓位低于设备/储能"],
 metrics=["BEST/CFETR 装置节点与招标","超导带材价格与产能","海外聚变公司融资/订单"]),
]

def node_card(n):
    who = " · ".join(f"{t['name']} {t['code']}" for t in n["tickers"][:3])
    return f"""<button class="node" data-id="{esc(n['name'])}">
<div class="nh"><b>{esc(n['name'])}</b><span class="loc">{esc(n['loc'])}</span></div>
<p>{esc(n['role'])}</p><div class="tags">{esc(' · '.join(n['tech'][:3]))}</div>
<div class="who">{esc(who)}</div></button>"""

STAGE_MAP = {
 "ai-computing":[0,0,1,1,1,2,2], "humanoid-robotics":[0,1,1,1,1,2], "advanced-display":[0,1,1,2,2],
 "solid-state-battery":[0,1,1,2], "rare-earth":[0,1,2,2], "energy-storage":[0,1,1,2],
 "low-altitude":[0,1,1,1,2,2], "commercial-space":[0,1,1,2], "innovative-drugs":[0,0,1,2],
 "fusion":[0,1,2,2],
}

def page(c):
    cols = ""
    buckets = [[] for _ in c["stages"]]
    idx = STAGE_MAP.get(c["slug"])
    if not idx or len(idx) != len(c["nodes"]):
        idx = [min(i * len(c["stages"]) // len(c["nodes"]), len(c["stages"]) - 1) for i in range(len(c["nodes"]))]
    for i, n in enumerate(c["nodes"]):
        buckets[idx[i]].append(n)
    for si, sname in enumerate(c["stages"]):
        cards = "".join(node_card(n) for n in buckets[si]) or '<div class="empty">本环节见相邻列</div>'
        cols += f"""<div class="col"><div class="colhead"><span>{si+1}</span><b>{esc(sname)}</b></div>{cards}</div>"""
    facts = "".join(f"<li><i></i><div>{esc(x)}</div></li>" for x in c["facts"])
    routes = "\n".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td><span class='m'>{esc(d)}</span></td><td>{esc(e)}</td><td>{esc(f)}</td></tr>" for a,b,d,e,f in c["routes"])
    prow = "\n".join(
        f"<tr data-v='{esc(t['verdict'])}'><td><b>{esc(t['name'])}</b><br><span class='code'>{t['code']}</span></td><td>{esc(n['name'])}</td><td>{esc(t['role'])}</td><td>{esc(t['edge'])}</td><td><span class='v {esc(t['verdict'])}'>{esc(t['verdict'])}</span></td></tr>"
        for n in c["nodes"] for t in n["tickers"])
    led = "\n".join(f"<li>{esc(x)}</li>" for x in c["picks"])
    metrics = "".join(f"<li><b>{i+1:02d}</b><div>{esc(x)}</div></li>" for i,x in enumerate(c["metrics"]))
    data = json.dumps({n["name"]: n for n in c["nodes"]}, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(c['name'])} · 产业链图谱 | 工业地图</title>
<style>{CSS}
.deep-hero{{padding:50px 0 38px}}
.map{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:14px}}
.col{{background:#fff;border:1px solid #e3e8ef}}
.colhead{{padding:13px 14px 9px;border-bottom:1px solid #eef2f7;background:#fbfcfe}}
.colhead span{{font:600 11px/1 ui-monospace,Menlo,monospace;color:#b08a3e;margin-right:6px}}
.colhead b{{font-size:14px}}
.node{{display:block;width:100%;text-align:left;background:#fff;border:0;border-bottom:1px solid #f0f3f8;padding:12px 14px;cursor:pointer;font-family:inherit}}
.node:hover{{background:#faf7ef}}
.node .nh{{display:flex;justify-content:space-between;align-items:baseline;gap:8px}}
.node .nh b{{font-size:14.5px}}
.node .loc{{font-size:10.5px;color:#8a6f34;background:#f8f1df;border:1px solid #eadfc4;padding:1px 6px;white-space:nowrap}}
.node p{{margin:5px 0 6px;font-size:12px;color:#5c6676;line-height:1.55}}
.node .tags{{font-size:11px;color:#3c4a5e}}
.node .who{{margin-top:6px;font-size:11.5px;color:#8a6f34}}
#drawer{{position:fixed;top:0;right:0;bottom:0;width:min(540px,94vw);background:#fff;border-left:1px solid #dfe5ee;box-shadow:-16px 0 40px rgba(16,24,40,.14);transform:translateX(102%);transition:transform .22s ease;z-index:120;display:flex;flex-direction:column}}
#drawer.open{{transform:none}}
#drawer .dh{{padding:18px 22px 14px;border-bottom:1px solid #eef2f7;display:flex;justify-content:space-between;gap:12px}}
#drawer .dh h3{{font-size:20px;margin:0}}
#drawer .dh .sub{{font-size:12px;color:#7b8698;margin-top:4px}}
#drawer .x{{border:1px solid #dfe5ee;background:#fff;width:30px;height:30px;cursor:pointer}}
#drawer .dc{{padding:18px 22px 40px;overflow:auto}}
#drawer h4{{font-size:12px;letter-spacing:.12em;color:#8a6f34;margin:20px 0 8px}}
#drawer p,#drawer li{{font-size:13px;line-height:1.75;color:#3c4654}}
#drawer ul{{padding-left:18px;margin:0}}
#drawer table{{width:100%;border-collapse:collapse;font-size:12px}}
#drawer th{{text-align:left;background:#f5f7fb;padding:6px 8px;border-bottom:1px solid #e3e8ef}}
#drawer td{{padding:7px 8px;border-bottom:1px solid #eef2f7;vertical-align:top;line-height:1.55}}
#drawer td:first-child{{white-space:nowrap}}
.drawer-mask{{position:fixed;inset:0;background:rgba(16,24,40,.28);opacity:0;pointer-events:none;transition:opacity .2s;z-index:110}}
.drawer-mask.open{{opacity:1;pointer-events:auto}}
.v{{font-size:11px;padding:1px 7px;border:1px solid #dfe5ee;color:#5c6676;white-space:nowrap}}
.v.重点{{background:#12263f;color:#fff;border-color:#12263f}}
.v.观察{{color:#9aa4b2}}
.picks{{margin-top:6px}}
.led{{margin:6px 0 0;padding-left:20px}}
.led li{{font-size:13px;line-height:1.9;color:#3c4654}}
@media(max-width:820px){{.map{{grid-template-columns:1fr}}}}
</style></head><body>
<nav class="snav"><a class="brand" href="../../index.html">工业地图</a><span class="sep">/</span><span>{esc(c['name'])}</span><span class="sp"></span><a href="../../index.html">全部产业链</a><span class="sep">|</span><a href="../../picks/">标的清单</a><a href="../../reports/">每日报告</a><span class="sep">|</span><a href="../../versions/">历史版本</a></nav>
<header class="hero deep-hero"><div class="wrap"><div class="kicker">{esc(c['group'])} · 已深研</div><h1>{esc(c['name'])}</h1>
<p class="tagline">{esc(c['tagline'])}</p>
<div class="meta-row"><span class="badge solid">已深研</span><span class="badge">{esc(c['stage'])}</span><span class="badge">{len(c['nodes'])} 个环节</span><span class="badge">{len({t['code'] for n in c['nodes'] for t in n['tickers']})} 只标的</span><span class="badge">数据口径 2026-12-01</span></div></div></header>
<main class="wrap main">
<section class="block"><h2>为什么现在看</h2><div class="sub">三条可核对的事实</div><ul class="facts">{facts}</ul></section>
<section class="block"><h2>产业链地图</h2><div class="sub">点节点看技术分支、重难点和全部标的；代码只用于定位</div><div class="map">{cols}</div></section>
<section class="block"><h2>技术路线</h2><div class="sub">谁在哪条路线上、成熟到什么程度</div><table class="tbl"><thead><tr><th>环节</th><th>路线</th><th>成熟度</th><th>国内玩家</th><th>关键指标</th></tr></thead><tbody>{routes}</tbody></table></section>
<section class="block"><h2>标的清单</h2><div class="sub">重点＝现在可跟、能按季度验证；跟踪＝逻辑成立但信号未到；观察＝只记录</div><table class="tbl"><thead><tr><th>标的</th><th>环节</th><th>角色</th><th>优势 / 进展</th><th>档位</th></tr></thead><tbody>{prow}</tbody></table></section>
<section class="block"><h2>本链结论：现在怎么选</h2><div class="sub">先看环节增量，再看验证信号；估值只给定性位置</div><ul class="led">{led}</ul><div class="note">估值位置：本页不逐一给 PE/目标价，需以最新财报与一致预期核对；档位只代表产业与验证优先级，不构成投资建议。</div></section>
<section class="block"><h2>跟踪指标</h2><ul class="metrics">{metrics}</ul></section>
</main>
<div class="drawer-mask" id="mask"></div><aside id="drawer"><div class="dh"><div><h3 id="dname"></h3><div class="sub" id="dsub"></div></div><button class="x" id="dclose">×</button></div><div class="dc" id="dbody"></div></aside>
<footer class="footer"><div class="wrap">工业地图 · {esc(c['name'])} · 数据 2026-12-01</div></footer>
<script>
const NODES={data};
const drawer=document.getElementById('drawer'),mask=document.getElementById('mask');
function openNode(k){{const n=NODES[k]; if(!n)return;
 document.getElementById('dname').textContent=n.name;
 document.getElementById('dsub').textContent=n.loc;
 const rows=n.tickers.map(t=>`<tr><td><b>${{t.name}}</b><span class="code">${{t.code}}</span></td><td>${{t.role}}</td><td>${{t.edge}}<br><span class="v">${{t.verdict}}</span></td></tr>`).join('');
 document.getElementById('dbody').innerHTML=`<h4>环节</h4><p>${{n.role}}</p><h4>技术分支</h4><ul>${{n.tech.map(x=>`<li>${{x}}</li>`).join('')}}</ul><h4>重难点</h4><ul>${{n.hard.map(x=>`<li>${{x}}</li>`).join('')}}</ul><h4>标的</h4><table><thead><tr><th>标的</th><th>角色</th><th>优势 / 档位</th></tr></thead><tbody>${{rows}}</tbody></table>`;
 drawer.classList.add('open');mask.classList.add('open');}}
document.querySelectorAll('.node').forEach(b=>b.addEventListener('click',()=>{{openNode(b.dataset.id);history.replaceState(null,'','#'+encodeURIComponent(b.dataset.id));}}));
const h=decodeURIComponent(location.hash.slice(1)); if(h) openNode(h);
function closeD(){{drawer.classList.remove('open');mask.classList.remove('open');}}
document.getElementById('dclose').onclick=closeD;mask.onclick=closeD;
document.addEventListener('keydown',e=>{{if(e.key==='Escape')closeD();}});
</script></body></html>"""

def picks_page():
    rows = []
    seen = set()
    for c in CHAINS:
        for n in c["nodes"]:
            for t in n["tickers"]:
                if t["verdict"] != "重点" or t["code"] in seen:
                    continue
                seen.add(t["code"])
                rows.append(f"<tr><td><b>{esc(t['name'])}</b><br><span class='code'>{t['code']}</span></td><td>{esc(c['name'])}<br><span class='sub'>{esc(n['name'])}</span></td><td>{esc(t['edge'])}</td><td>{esc(t['signal'] or '—')}</td><td>{esc(t['kill'] or '—')}</td></tr>")
    rows = "\n".join(rows)
    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>标的清单 · 2026-12-01 | 工业地图</title><style>{CSS}
.pick-hero{{padding:52px 0 38px}}
.ptable{{width:100%;border-collapse:collapse;background:#fff;border:1px solid #e3e8ef;font-size:12px}}
.ptable th{{text-align:left;background:#12263f;color:#fff;padding:9px 10px;font-size:11px}}
.ptable td{{padding:10px;border-bottom:1px solid #eef2f7;vertical-align:top;line-height:1.65}}
.ptable td:first-child{{white-space:nowrap;width:110px}}
.ptable td:nth-child(2){{width:170px}}
.code{{font:10.5px ui-monospace,Menlo,monospace;color:#8a6f34}}
.sub{{display:block;font-size:11px;color:#7b8698}}
.how{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:14px 0 4px}}
.how div{{background:#fff;border:1px solid #e3e8ef;padding:14px}}
.how b{{font-size:13px}} .how p{{font-size:11.5px;color:#6b7c93;line-height:1.75;margin-top:6px}}
@media(max-width:820px){{.how{{grid-template-columns:1fr 1fr}}.ptable{{display:block;overflow:auto}}}}
</style></head><body>
<nav class="snav"><a class="brand" href="../index.html">工业地图</a><span class="sep">/</span><span>标的清单</span><span class="sp"></span><a href="../index.html">全部产业链</a><span class="sep">|</span><a href="../versions/">历史版本</a></nav>
<header class="hero pick-hero"><div class="wrap"><div class="kicker">2026-12-01 · {VER}</div><h1>现在值得关注的标的</h1>
<p class="tagline">从 12 条产业链里挑出「环节有增量、两个季度内能验证」的标的。只给档位与验证信号，不给目标价；估值与买点请回到个股财报核对。</p>
<div class="meta-row"><span class="badge solid">{len(rows.splitlines())} 只重点标的</span><span class="badge">12 条产业链</span><span class="badge">数据 2026-12-01</span></div></div></header>
<main class="wrap main">
<section class="block"><h2>怎么用这张表</h2><div class="how">
<div><b>① 看环节</b><p>先确认标的是不是卡在增量环节：国产化率低、扩产最猛、价格上行。</p></div>
<div><b>② 看验证</b><p>只选两个季度内能用订单、验收、价格或 BD 首付验证的逻辑。</p></div>
<div><b>③ 看档位</b><p>重点＝现在跟；跟踪＝等信号；观察＝只记录。不要把所有名字当推荐。</p></div>
<div><b>④ 看估值</b><p>本表不给 PE/目标价；高位板块（算力、设备）尤其要先算隐含预期。</p></div>
</div></section>
<section class="block"><h2>重点标的（{len(rows.splitlines())}）</h2><div class="sub">按产业链顺序排列，不代表排名</div>
<table class="ptable"><thead><tr><th>标的</th><th>链 / 环节</th><th>为什么现在看</th><th>验证信号</th><th>证伪条件</th></tr></thead><tbody>{rows}</tbody></table>
<div class="note">数据来自公开财报、公司公告/IR 与行业研报（2026Q1—Q3）；档位是研究优先级，不是买入建议。估值与仓位需结合个人约束另行判断。</div>
</section>
</main><footer class="footer"><div class="wrap">工业地图 · 标的清单 · {VER} · 数据 2026-12-01</div></footer></body></html>"""

def main():
    for c in CHAINS:
        d = os.path.join(ROOT, "chains", c["slug"]); os.makedirs(d, exist_ok=True)
        io.open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page(c))
    d = os.path.join(ROOT, "picks"); os.makedirs(d, exist_ok=True)
    io.open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(picks_page())
    print("chains:", len(CHAINS), "picks page ok")

if __name__ == "__main__":
    main()
