#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成产业链简报页、总入口与版本快照。用法见 AGENTS.md。"""
import io, json, os, re, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CSS = """
:root{--navy:#0d1c30;--ink:#12263f;--line:#e3e8ef;--muted:#6b7c93;--accent:#c8a45c;--bg:#f7f8fa}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"Noto Sans SC","PingFang SC",system-ui,-apple-system,sans-serif;background:var(--bg);color:var(--ink);line-height:1.7;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
.wrap{max-width:1080px;margin:0 auto;padding:0 24px}
.snav{position:sticky;top:0;z-index:80;display:flex;align-items:center;gap:10px;height:42px;padding:0 18px;background:#0d1c30;border-bottom:1px solid rgba(255,255,255,.1);font-size:12px;color:#b9c8da}
.snav a{color:#b9c8da}.snav a:hover{color:#fff}
.snav .brand{font-family:"Noto Serif SC","Songti SC",Georgia,serif;font-weight:700;letter-spacing:.08em;color:#fff;font-size:13px}
.snav .sep{color:#5b6f88}.snav .sp{margin-left:auto}
.hero{background:linear-gradient(135deg,#0d1c30,#16304f 62%,#1c3d63);color:#e8eff8;padding:46px 0 40px;position:relative;overflow:hidden}
.hero::after{content:"";position:absolute;right:-100px;top:-120px;width:380px;height:380px;border-radius:50%;background:radial-gradient(circle,rgba(200,164,92,.16),transparent 68%)}
.kicker{font-size:10.5px;letter-spacing:.22em;color:#c8b189;text-transform:uppercase;margin-bottom:12px}
h1{font-family:"Noto Serif SC","Songti SC",Georgia,serif;font-size:34px;font-weight:700;letter-spacing:.04em;line-height:1.3}
.tagline{margin-top:14px;max-width:720px;color:#bac9db;font-size:13.5px;line-height:1.9}
.meta-row{display:flex;flex-wrap:wrap;gap:8px;margin-top:20px;align-items:center}
.badge{font-size:11px;padding:3px 10px;border:1px solid rgba(255,255,255,.24);color:#e8eff8;background:rgba(255,255,255,.06)}
.badge.solid{background:#c8a45c;border-color:#c8a45c;color:#0d1c30;font-weight:600}
.main{padding:8px 0 40px}
.block{padding:34px 0 6px;border-bottom:1px solid var(--line)}
.block:last-child{border-bottom:0}
h2{font-family:"Noto Serif SC","Songti SC",Georgia,serif;font-size:19px;font-weight:700;letter-spacing:.03em;margin-bottom:8px}
.sub{font-size:11.5px;color:var(--muted);letter-spacing:.08em;margin-bottom:18px}
.facts{list-style:none}
.facts li{display:grid;grid-template-columns:14px 1fr;gap:10px;font-size:13.5px;color:#33475f;padding:9px 0;line-height:1.85}
.facts li i{width:6px;height:6px;background:var(--accent);display:block;margin-top:9px}
table{width:100%;border-collapse:collapse;font-size:12.5px;margin-top:6px}
th{background:#12263f;color:#e8eff8;font-weight:500;font-size:11px;letter-spacing:.06em;padding:9px 10px;text-align:left}
td{padding:10px;border-bottom:1px solid var(--line);vertical-align:top;color:#33475f}
td.stage{color:#0d1c30;font-weight:600;white-space:nowrap}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:6px}
.mini{background:#fff;border:1px solid var(--line);padding:16px 18px}
.mini h4{font-size:13px;font-weight:600;margin-bottom:7px}
.mini p{font-size:12.5px;color:var(--muted);line-height:1.8}
.metrics{list-style:none}
.metrics li{display:flex;gap:12px;padding:8px 0;font-size:13px;color:#33475f}
.metrics li b{font-family:"Noto Serif SC",Georgia,serif;color:var(--accent);min-width:18px}
.prio{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0 6px}
.prio span{font-size:12px;padding:5px 11px;border:1px solid var(--line);background:#fff}
.prio span.p0{border-color:#e2d3ae;background:#fdfaf3;color:#8a6f34;font-weight:600}
.note{font-size:11.5px;color:#8492a6;line-height:1.9;padding:22px 0 0}
.sitefoot{border-top:1px solid var(--line);padding:22px 0 40px;font-size:11.5px;color:#8492a6;line-height:1.9}
.back{display:inline-block;margin-top:6px;font-size:12px;color:#8a6f34}
@media(max-width:820px){.grid3{grid-template-columns:1fr}h1{font-size:27px}.hero{padding:34px 0 30px}table{font-size:11.5px}td,th{padding:7px 6px}}
"""

CHAINS = [
 dict(slug="transmission-equipment", name="特高压与电网设备", group="政策主线", status="built",
   tagline="十五五电网投资抬到 4 万亿量级，特高压与主网设备是最确定的一条“量的链条”。",
   stage="已建图谱 · 订单兑现期",
   facts=["国网“十五五”投资约 4 万亿元（十四五 2.9 万亿元），2026 年首超 8000 亿元、同比约 +15%；南网 2026 年 1800 亿元。",
          "2026 年前三批特高压设备招标 292.61 亿元，已超 2025 全年 220.62 亿元；十五五规划投运 15 回特高压直流。",
          "中国西电 2026 年公告中标合计 71.43 亿元，约当 2025 年营收 30%；特高压份额 17.5% 第一、主网变电 8% 第一。"],
   rows=[("一次设备·变压器","换流变、电力变压器，价值量最高","中国西电 601179 / 特变电工 600089"),
         ("一次设备·开关","GIS、断路器，特高压招标主力","平高电气 600312 / 中国西电 601179"),
         ("二次设备·控保","继电保护、调度自动化","国电南瑞 600406 / 许继电气 000400"),
         ("成套与EPC","变电站成套、海外总包","思源电气 002028 / 中国西电 601179")],
   hard=[("换流变与套管","高电压等级绝缘、套管与分接开关长期依赖进口，交付周期是瓶颈。"),
         ("招标节奏","特高压核准与招标批次决定当年收入确认，季度间波动大。"),
         ("回款与现金流","电网客户账期长，收入增长常先于现金流转正。")],
   metrics=["国网/南网年度投资与特高压招标批次金额（3 月、6 月、9 月披露窗口）","特高压直流核准与开工条数（十五五规划 15 回）","龙头公司中标份额与在手订单/营收比"],
   p0=["中国西电 601179","平高电气 600312","国电南瑞 600406"], p1=["许继电气 000400","思源电气 002028","特变电工 600089"]),

 dict(slug="semiconductor-equipment", name="半导体设备与材料", group="政策主线", status="built",
   tagline="AI 需求与国产替代双轮驱动，设备材料是 2026 上半年最强的一条主线。",
   stage="主升 · 2026H1 板块 +147%",
   facts=["2026 年上半年半导体设备与材料板块上涨 147.18%，板块内近 50 只个股年内翻倍（财联社年中盘点）。",
          "钨等关键资源出口管制推动六氟化钨等材料供应链重构，中船特气自 4 月起大幅上行。",
          "HBM4 等新一代存储量产使靶材消耗较传统工艺提升 3—5 倍，材料端出现结构性增量。"],
   rows=[("设备·刻蚀/薄膜","刻蚀、PECVD、ALD 等前道核心设备","北方华创 002371 / 中微公司 688012 / 拓荆科技 688072"),
         ("材料·电子特气/硅片","六氟化钨、高纯靶材、大硅片","中船特气 688146 / 沪硅产业 688126"),
         ("制造·晶圆代工","成熟制程扩产与先进制程突破","中芯国际 688981"),
         ("存储","NOR/DRAM 与 HBM 配套","兆易创新 603986"),
         ("封测","先进封装、Chiplet","长电科技 600584")],
   hard=[("先进制程设备","光刻与部分核心零部件仍受出口管制约束，国产化率低。"),
         ("材料一致性","电子级纯度、批次稳定性决定客户验证周期，认证慢。"),
         ("存储代差","HBM 与高端 DRAM 的技术代差仍在，扩产受设备与专利限制。")],
   metrics=["国内晶圆厂资本开支与设备招标中标金额","出口管制清单与许可变化（月度跟踪）","存储价格与 HBM 产能爬坡节奏"],
   p0=["北方华创 002371","中微公司 688012","中船特气 688146"], p1=["拓荆科技 688072","沪硅产业 688126","兆易创新 603986","长电科技 600584"]),

 dict(slug="ai-computing", name="AI 算力与光模块", group="AI 与技术革命", status="built",
   tagline="海外云厂资本开支上修叠加 1.6T 放量，算力链仍是全市场成交额的重心。",
   stage="高位景气 · 成交额集中",
   facts=["2026 年上半年 CPO 板块 +91.98%、PCB +76.60%、液冷服务器 +32.42%（财联社年中盘点）。",
          "中际旭创以 2.83 万亿元成交额居全市场第一，新易盛 2.45 万亿元次之；算力链占据万亿成交榜多数席位。",
          "800G 订单饱满、1.6T 开启批量交付，北美云厂 Capex 上修是核心驱动。"],
   rows=[("光模块","800G/1.6T 光模块与光引擎","中际旭创 300308 / 新易盛 300502 / 天孚通信 300394"),
         ("PCB/载板","高多层板、HDI、AI 服务器主板","沪电股份 002463 / 胜宏科技 300476"),
         ("服务器与 ODM","AI 服务器整机与代工","工业富联 601138 / 浪潮信息 000977"),
         ("算力芯片","GPU/DCU 与推理芯片","寒武纪 688256 / 海光信息 688041"),
         ("网络设备","交换机、光互连","中兴通讯 000063")],
   hard=[("1.6T 良率与功耗","光引擎耦合、硅光方案良率与散热是放量关键。"),
         ("CPO 封装","共封装光学对封装精度与可维护性要求高，产业链尚未定型。"),
         ("高端 PCB 产能","高多层、高频高速板材产能紧张，扩产周期长。")],
   metrics=["北美四大云厂季度 Capex 与指引","800G/1.6T 光模块月度出货与价格","AI 服务器交付量与 GPU 供给"],
   p0=["中际旭创 300308","新易盛 300502","沪电股份 002463"], p1=["天孚通信 300394","胜宏科技 300476","工业富联 601138","寒武纪 688256"]),

 dict(slug="humanoid-robotics", name="人形机器人与具身智能", group="AI 与技术革命", status="built",
   tagline="从样机走向量产，卡点不在整机，而在零部件一致性、成本与泛化能力。",
   stage="主题发酵 · 量产前夜",
   facts=["高盛把 2026 年全球人形机器人出货预测上调至 7.5 万台，2030 年约 89 万台、2035 年约 650 万台。",
          "摩根士丹利把 2026 年中国出货预测由 2.8 万台上调至 5 万台，2030 年 44.6 万台。",
          "“十五五”规划把具身智能列入未来产业；2026 年前 5 月行业收入同比 +22.4%，本体与整机 +30.1%，绝对规模仍在百亿元量级。"],
   rows=[("减速器","谐波/RV 减速器，关节核心","绿的谐波 688017 / 双环传动 002472"),
         ("丝杠","行星滚柱丝杠，直线关节","五洲新春 603667"),
         ("电机","空心杯电机、无框力矩电机","鸣志电器 603728"),
         ("执行器总成","关节模组、热管理","三花智控 002050 / 拓普集团 601689"),
         ("本体与灵巧手","整机、灵巧手、场景落地","埃斯顿 002747 / 兆威机电 003021")],
   hard=[("零部件一致性与寿命","减速器、丝杠、灵巧手在长期重复负载下的精度衰减仍是量产障碍。"),
         ("成本","单机成本需降到可商用区间，当前核心零部件占比过高。"),
         ("泛化能力","具身大模型在真实场景的泛化不足，高质量交互数据稀缺。")],
   metrics=["特斯拉 Optimus 产量与 BOM 成本","国内人形机器人季度出货量与中标订单","核心零部件价格年降幅度"],
   p0=["三花智控 002050","拓普集团 601689","绿的谐波 688017"], p1=["双环传动 002472","鸣志电器 603728","兆威机电 003021","埃斯顿 002747"]),

 dict(slug="advanced-display", name="新型显示与玻璃基板", group="AI 与技术革命", status="built",
   tagline="玻璃基板是先进封装与显示的交汇点，2026 上半年涨得最猛的分支之一。",
   stage="主升 · 2026H1 +106.66%",
   facts=["2026 年上半年玻璃基板板块上涨 106.66%，沃格光电为板块代表（财联社年中盘点）。",
          "AI 芯片先进封装向玻璃基板迁移，TGV 通孔与高平整度成为新工艺门槛。",
          "面板行业稼动率与价格自 2025 年下半年起温和修复，大尺寸化延续。"],
   rows=[("玻璃基板/载板","TGV 玻璃通孔、玻璃载板","沃格光电 603773 / 凯盛科技 600552"),
         ("面板制造","LCD/OLED 大尺寸面板","京东方A 000725 / TCL科技 000100"),
         ("基板材料与设备","玻璃基材、薄化与镀膜设备","彩虹股份 600707")],
   hard=[("TGV 工艺","高深径比通孔、金属化填充与良率控制。"),
         ("大尺寸薄化","厚度均匀性与翘曲控制，影响封装良率。"),
         ("客户验证","先进封装客户认证周期长，量产订单能见度低。")],
   metrics=["面板价格与稼动率（月度）","玻璃基板送样/量产进度","Micro LED 与先进封装客户导入"],
   p0=["沃格光电 603773","京东方A 000725","凯盛科技 600552"], p1=["TCL科技 000100","彩虹股份 600707"]),

 dict(slug="solid-state-battery", name="固态电池", group="供需与资源", status="built",
   tagline="半固态已经上车，全固态还在工程化深水区；主题热度高，兑现要看 2027。",
   stage="主题波动 · 工程化早期",
   facts=["2025 年国内半固态装车约 31.7GWh，占动力电池装机约 4%；2026 被视为半固态量产元年（新浪财经 2026-11-03）。",
          "宁德时代硫化物全固态电芯能量密度突破 500Wh/kg，规划 2027 年小批量；国轩高科“金石”突破 400Wh/kg、中试线建成。",
          "行业时间表：2027 年前后小批量装车，2030 年后规模化；固态电池指数截至 2026-11-26 较年内高点跌超七成（财新）。"],
   rows=[("电芯","半固态/全固态电芯与中试线","宁德时代 300750 / 亿纬锂能 300014 / 国轩高科 002074"),
         ("正极","高镍、富锂锰基","当升科技 300073 / 容百科技 688005"),
         ("负极与设备","硅碳负极、干法电极、等静压","璞泰来 603659"),
         ("电解质","硫化物/氧化物电解质","天赐材料 002709")],
   hard=[("固-固界面","界面阻抗与循环稳定性决定寿命，是全线最大难点。"),
         ("锂金属负极","膨胀与枝晶问题未解，安全验证周期长。"),
         ("制造工艺","干法电极、等静压良率与超干环境，设备仍在定型。")],
   metrics=["全固态中试线投产与装车公告（区分下线/装车/规划）","电芯成本（元/Wh）与良率","车企定点与小批量订单"],
   p0=["宁德时代 300750","国轩高科 002074","当升科技 300073"], p1=["亿纬锂能 300014","容百科技 688005","璞泰来 603659","天赐材料 002709"]),

 dict(slug="rare-earth", name="稀土永磁与战略资源", group="供需与资源", status="built",
   tagline="供给刚性叠加机器人、新能源需求，战略资源正在被重新定价。",
   stage="低位反弹 · 供给约束",
   facts=["2026-12-01 稀土板块单日涨停潮，北方稀土、盛和资源、中稀有色、中国稀土集体封板。",
          "“十五五”规划明确持续增强稀土、稀有金属、超硬材料等竞争优势，加强战略性矿产高质高效综合利用。",
          "出口管制与配额管理强化了供给端刚性，氧化镨钕价格中枢较 2025 年抬升。"],
   rows=[("资源与冶炼","稀土矿、冶炼分离、配额","北方稀土 600111 / 中国稀土 000831 / 盛和资源 600392 / 中稀有色 600259"),
         ("永磁材料","钕铁硼磁材，机器人/新能源车/风电","金力永磁 300748 / 正海磁材 300224")],
   hard=[("配额与出口管制","总量指标与出口许可直接决定量与价，政策弹性大。"),
         ("冶炼分离环保","氨氮与放射性废渣处理约束产能扩张。"),
         ("高端磁材一致性","高牌号磁体的一致性决定能否进入车规与机器人供应链。")],
   metrics=["氧化镨钕现货价格（日度）","年度开采/冶炼配额与出口量","磁材企业开工率与库存"],
   p0=["北方稀土 600111","金力永磁 300748","中国稀土 000831"], p1=["盛和资源 600392","中稀有色 600259","正海磁材 300224"]),

 dict(slug="energy-storage", name="新型储能", group="政策主线", status="built",
   tagline="容量电价给独立储能“保底收益”，行业从装机导向转向效益导向。",
   stage="政策落地 · 结构升级",
   facts=["“十五五”新型电力系统规划：新增新型储能约 1.6 亿千瓦，2030 年达到 3 亿千瓦，其中电网侧独立储能 1.4 亿千瓦。",
          "截至 2026 年 6 月底，全国新型储能装机 1.53 亿千瓦/3.96 亿千瓦时，同比 +61%（国家能源局）。",
          "2026 年 1 月 114 号文首次建立发电侧独立储能容量电价机制；上半年独立储能新增占比升至 69.3%（CNESA）。"],
   rows=[("电芯","储能专用大容量电芯","宁德时代 300750 / 亿纬锂能 300014"),
         ("PCS 与系统","变流器、系统集成、EMS","阳光电源 300274 / 科华数据 002335"),
         ("集成与出海","集装箱储能、海外大储","派能科技 688063 / 南都电源 300068")],
   hard=[("收益模型","容量电价+现货+辅助服务叠加，各省规则差异大，项目 IRR 测算复杂。"),
         ("安全与寿命","热失控与循环衰减决定全生命周期成本。"),
         ("产能过剩","电芯环节产能充裕，价格竞争压缩毛利。")],
   metrics=["各省容量电价细则与独立储能清单","储能 EPC 中标价格（元/Wh）","月度新增装机与利用小时"],
   p0=["阳光电源 300274","宁德时代 300750","科华数据 002335"], p1=["亿纬锂能 300014","派能科技 688063","南都电源 300068"]),

 dict(slug="low-altitude", name="低空经济", group="政策主线", status="built",
   tagline="从概念展示转入适航攻坚，2026 是取证与量产的关键年。",
   stage="适航攻坚 · 商业化前夜",
   facts=["新修订《民用航空法》2026-07-01 施行，首设“发展促进”专章，明确 300 米以下分类分级管理。",
          "民航局 2026 年 5 月设立低空安全司；《动力提升航空器适航标准》把 9 座以下、5700kg 以内纯电 eVTOL 纳入审定体系。",
          "时的科技 E20 预计 2027 年取证、在手订单超 1000 架；峰飞 5 吨级货运 eVTOL 完成转换飞行。"],
   rows=[("整机","eVTOL、通航飞机、无人机","万丰奥威 002085 / 纵横股份 688070"),
         ("运营","通航运营、低空文旅、物流","中信海直 000099"),
         ("空管与信息化","空域管理、飞行服务平台","莱斯信息 688631"),
         ("动力与配套","航空发动机、电池、复合材料","宗申动力 001696")],
   hard=[("适航审定","TC/PC 取证周期长，2027 是窗口期，进度决定商业化时点。"),
         ("空域与安全","分类分级管理落地、航线审批与低空保险体系仍在建设。"),
         ("经济性","电池能量密度限制航程，单座公里成本需靠规模化下降。")],
   metrics=["型号合格证（TC）与生产许可证进度","起降场/航线开通数量","eVTOL 在手订单与交付"],
   p0=["万丰奥威 002085","中信海直 000099","莱斯信息 688631"], p1=["纵横股份 688070","宗申动力 001696"]),

 dict(slug="commercial-space", name="商业航天与卫星互联网", group="政策主线", status="built",
   tagline="火箭复用与卫星批产降本，航空航天被列为新兴支柱产业。",
   stage="组网加速 · 降本竞赛",
   facts=["“十五五”规划把航空航天列为新兴支柱产业，政府工作报告提出加快发展卫星互联网。",
          "2026-07 引力一号（遥四）完成首次远海发射，将 9 颗卫星送入预定轨道，刷新民营商业航天海上发射入轨重量纪录。",
          "卫星互联网纳入新基建，低轨星座组网进入密集发射期。"],
   rows=[("火箭配套","发动机铜合金、3D 打印结构件","斯瑞新材 688102 / 铂力特 688333"),
         ("卫星制造","卫星平台、载荷、星上电子","中国卫星 600118 / 航天电子 600879"),
         ("通信载荷","星载相控阵、射频芯片","上海瀚讯 300762 / 铖昌科技 001270"),
         ("运营服务","卫星通信运营、地面站","中国卫通 601698")],
   hard=[("发射成本","一箭多星与可回收技术决定单公斤入轨成本。"),
         ("卫星批产","脉动生产线与一致性测试能力，决定组网速度。"),
         ("频轨资源","低轨频率与轨道位置申报竞争激烈。")],
   metrics=["年度发射次数与入轨卫星数","单公斤入轨报价","星座组网完成率与终端出货"],
   p0=["中国卫星 600118","航天电子 600879","铖昌科技 001270"], p1=["上海瀚讯 300762","斯瑞新材 688102","铂力特 688333","中国卫通 601698"]),

 dict(slug="innovative-drugs", name="创新药", group="政策主线", status="built",
   tagline="BD 出海从偶发事件变成系统性能力，行情开始检验真业绩。",
   stage="出海高景气 · 业绩验证",
   facts=["2026 上半年创新药 BD 共 81 笔、潜在总额约 1100 亿美元，已达 2025 年全年的约 80%（国家药监局）。",
          "前三季度对外技术授权约 1300 亿美元；恒瑞与 BMS 合作潜在总额约 152 亿美元、石药与阿斯利康 185 亿美元。",
          "上半年 BD 平均首付款 0.6 亿美元、同比 +38%，平均总包 10.6 亿美元、同比 +22%（东方证券）。"],
   rows=[("大型药企","商业化与 BD 兑现","恒瑞医药 600276"),
         ("Biotech","双抗/ADC 等管线与授权","百济神州 688235 / 荣昌生物 688331 / 君实生物 688159"),
         ("CXO","研发与生产外包","药明康德 603259"),
         ("商业化平台","代理、渠道与出海","复星医药 600196")],
   hard=[("首付款占比","总包是天花板不是地板，多数对价绑定临床与商业化里程碑。"),
         ("临床风险","III 期读数与海外审批仍是个股级别的生死线。"),
         ("商业化能力","授权之后能否自建团队、进入医保与放量。")],
   metrics=["季度 BD 笔数与首付款总额","重点品种 III 期数据读出（ASCO/ESMO/WCLC）","医保谈判与入院放量"],
   p0=["恒瑞医药 600276","百济神州 688235","荣昌生物 688331"], p1=["药明康德 603259","君实生物 688159","复星医药 600196"]),

 dict(slug="fusion", name="可控核聚变", group="未来产业", status="built",
   tagline="未来能源的终局选项，工程化仍在早期，二级市场以主题交易为主。",
   stage="主题早期 · 工程验证",
   facts=["“十五五”规划把氢能和核聚变能列为未来产业，要求构建未来产业全链条培育体系。",
          "2026 年 7 月 ITER 装置建设进展顺利；海外聚变企业完成纳斯达克上市，全球融资热度上行。",
          "国内 BEST、CFETR 等装置推进，超导带材与第一壁材料是先行受益环节。"],
   rows=[("超导材料","低温/高温超导带材、磁体","西部超导 688122 / 永鼎股份 600105 / 联创光电 600363"),
         ("真空与偏滤器","真空室、偏滤器部件","国光电气 688776"),
         ("第一壁材料","钨铜、面向等离子体材料","安泰科技 000969")],
   hard=[("等离子体稳定","长脉冲高参数运行仍未工程化验证。"),
         ("第一壁寿命","中子辐照与热疲劳下的材料寿命决定维护成本。"),
         ("氚自持","氚增殖包层与燃料循环尚未闭环。")],
   metrics=["BEST/CFETR 装置节点与招标","超导带材价格与产能","海外聚变公司融资与订单"],
   p0=["西部超导 688122","联创光电 600363","国光电气 688776"], p1=["永鼎股份 600105","安泰科技 000969"]),
]

GROUP_ORDER = ["政策主线", "AI 与技术革命", "供需与资源", "未来产业"]
GROUP_DESC = {
 "政策主线": "十五五规划与部委文件直接定调，订单与招标可验证。",
 "AI 与技术革命": "由算力与模型能力外溢驱动，节奏快、波动大。",
 "供需与资源": "供给刚性叠加需求增量，价格是最直接的信号。",
 "未来产业": "方向确定、时点不确定，先看工程节点而不是业绩。",
}


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def chain_page(c, idx):
    rows = "\n".join(f"<tr><td class='stage'>{esc(a)}</td><td>{esc(b)}</td><td>{esc(d)}</td></tr>" for a, b, d in c["rows"])
    facts = "\n".join(f"<li><i></i><div>{esc(x)}</div></li>" for x in c["facts"])
    hard = "\n".join(f"<div class='mini'><h4>{esc(a)}</h4><p>{esc(b)}</p></div>" for a, b in c["hard"])
    metrics = "\n".join(f"<li><b>{i+1:02d}</b><div>{esc(x)}</div></li>" for i, x in enumerate(c["metrics"]))
    p0 = "".join(f"<span class='p0'>{esc(x)}</span>" for x in c["p0"])
    p1 = "".join(f"<span>{esc(x)}</span>" for x in c["p1"])
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(c['name'])} · 产业链简报 | 工业地图</title>
<style>{CSS}</style>
</head>
<body>
<nav class="snav"><a class="brand" href="../../index.html">工业地图</a><span class="sep">/</span><span>产业链</span><span class="sp"></span><a href="../../index.html">全部产业链</a><a href="../../reports/">每日报告</a><span class="sep">|</span><a href="../../versions/">历史版本</a></nav>

<header class="hero">
  <div class="wrap">
    <div class="kicker">{esc(c['group'])} · Chain {idx:02d}</div>
    <h1>{esc(c['name'])}</h1>
    <p class="tagline">{esc(c['tagline'])}</p>
    <div class="meta-row">
      <span class="badge solid">待深研</span>
      <span class="badge">{esc(c['stage'])}</span>
      <span class="badge">更新 2026-12-01</span>
      <span class="badge">数据口径 2026-12-01</span>
    </div>
  </div>
</header>

<main class="wrap main">
  <section class="block">
    <h2>为什么现在看</h2>
    <div class="sub">三条可核对的事实，而不是三条故事</div>
    <ul class="facts">{facts}</ul>
  </section>

  <section class="block">
    <h2>产业链拆解</h2>
    <div class="sub">环节 → 做什么 → 谁在做（代码为线索，不代表推荐）</div>
    <table>
      <thead><tr><th style="width:22%">环节</th><th style="width:36%">价值与作用</th><th>代表标的</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </section>

  <section class="block">
    <h2>这一环难在哪</h2>
    <div class="sub">重难点与技术分支，决定谁能吃到下一段增量</div>
    <div class="grid3">{hard}</div>
  </section>

  <section class="block">
    <h2>跟踪什么</h2>
    <div class="sub">三个能证伪的指标，比结论更重要</div>
    <ul class="metrics">{metrics}</ul>
  </section>

  <section class="block">
    <h2>研究优先级</h2>
    <div class="sub">先看 P0，再看 P1；本页为线索层，未做估值与财务核验</div>
    <div class="prio">{p0}</div>
    <div class="prio">{p1}</div>
    <a class="back" href="../../index.html">← 返回全部产业链</a>
  </section>

  <div class="note">
    本页为产业链线索层简报，标的与代码仅用于定位，未做完整财务与估值核验，不构成投资建议。数据截至 2026-12-01，来源包括财联社、国家能源局、国家发改委、国家药监局、新华社、证券时报、新浪财经等公开报道与政策文件；个股行情以当日收盘为准。
  </div>
</main>

<footer class="sitefoot"><div class="wrap">工业地图 · {esc(c['name'])} · 版本 v2026.12.01</div></footer>
</body>
</html>
"""



WATCH = [
 ("北方华创","002371","半导体设备与材料","刻蚀 / 薄膜平台","存储扩产下单品类最多，2026Q1 营收 +26%，刻蚀与薄膜各超百亿","季度合同负债与订单；毛利率是否止跌","毛利率继续下滑、存储份额被中微/拓荆分流"),
 ("中微公司","688012","半导体设备与材料","刻蚀 / 薄膜 / 量检测","90:1 验证、140:1 结果、钨/钼金属化放量；前三季营收 +28%","存储客户 90:1 验收；钼 ALD 重复订单","验收延期、存储订单增速回落"),
 ("拓荆科技","688072","半导体设备与材料","PECVD / ALD / 混合键合","2026Q1 营收 +57%，在手订单 110 亿，键合卡位 HBM/3D","混合键合设备验收；合同负债","键合验证失败、PECVD 份额被侵蚀"),
 ("盛美上海","688082","半导体设备与材料","清洗 / 电镀 / CMP","全球清洗第四，2026-09 在手 170.73 亿 +88%，新签 +147%","季度新签订单；先进封装电镀放量","新签增速转负、清洗价格战"),
 ("中科飞测","688361","半导体设备与材料","量检测","量检测国产化仅约 10%，是设备链最稀缺的空白之一","新机型客户验收；重复订单","验证不及预期、KLA 降价保份额"),
 ("中际旭创","300308","AI 算力与光模块","800G / 1.6T 光模块","1.6T 开始批量交付，北美云厂 Capex 上修是核心驱动","1.6T 出货占比与毛利率；云厂 Capex 指引","Capex 下修、1.6T 良率或价格不及预期"),
 ("阳光电源","300274","新型储能","储能 PCS / 系统集成","114 号文给出容量电价，2026H1 独立储能占比 69.3%，装机 +61%","国内独立储能招标；海外大储订单","价格战、容量电价落地延迟"),
 ("恒瑞医药","600276","创新药","BD 出海 / 创新药","2026H1 中国创新药 BD 81 笔、约 1100 亿美元，达 2025 全年 80%","新 BD 首付与里程碑；III 期数据","临床失败、BD 节奏放缓"),
]

def watch_rows():
    return "\n".join(f"<tr><td><b>{esc(a)}</b><br><span class='wcode'>{b}</span></td><td>{esc(c)}<br><span class='wsub'>{esc(d)}</span></td><td>{esc(e)}</td><td>{esc(f)}</td><td>{esc(g)}</td></tr>" for a,b,c,d,e,f,g in WATCH)


def card(c):
    badge = "已建图谱" if c["status"] == "built" else "待深研"
    cls = "badge solid" if c["status"] == "built" else "badge"
    first = c["rows"][0][0]
    return f"""<a class="card" href="chains/{c['slug']}/">
  <div class="card-top"><span class="tag">{esc(c['group'])}</span><span class="{cls}">{badge}</span></div>
  <h3>{esc(c['name'])}</h3>
  <p>{esc(c['tagline'])}</p>
  <div class="meta"><span class="chip">{esc(c['stage'])}</span><span class="chip">{esc(first)}</span></div>
  <div class="tick">{esc(c['p0'][0])} · {esc(c['p0'][1])}</div>
  <div class="go"><span>查看链条</span><b>→</b></div>
</a>"""


def build_index(version="v2026.12.01"):
    codes=set()
    for c in CHAINS:
        for r in c['rows']: codes.update(re.findall(r'\b\d{6}\b', r[2]))
        for x in c['p0']+c['p1']: codes.update(re.findall(r'\b\d{6}\b', x))
    n=len(codes)
    built=sum(1 for c in CHAINS if c['status']=='built')
    brief=len(CHAINS)-built
    brief_badge=f'{brief_badge}' if brief else ''
    cards_by_group = {g: [] for g in GROUP_ORDER}
    for c in CHAINS:
        cards_by_group[c["group"]].append(card(c))
    sections = ""
    for g in GROUP_ORDER:
        sections += f"""<section class="section">
    <div class="sec-head"><h2>{g}</h2><em>{esc(GROUP_DESC[g])}</em></div>
    <div class="cards">{''.join(cards_by_group[g])}</div>
  </section>
"""
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>工业地图 · 产业链图谱与个股研究</title>
<meta name="description" content="当前市场热门产业链的结构、重难点、代表标的与研究优先级。">
<style>
{CSS}
.hero{{padding:56px 0 46px}}
.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:#e3e8ef;border-bottom:1px solid #e3e8ef}}
.stat{{background:#fff;padding:20px 24px}}
.stat b{{font-family:"Noto Serif SC","Songti SC",Georgia,serif;font-size:22px;display:block;line-height:1.25}}
.stat span{{font-size:11px;color:#6b7c93;letter-spacing:.06em}}
.section{{padding:40px 0 6px}}
.sec-head{{display:flex;align-items:baseline;gap:12px;margin-bottom:18px}}
.sec-head em{{font-style:normal;font-size:11.5px;color:#6b7c93}}
.cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}
.card{{background:#fff;border:1px solid #e3e8ef;padding:20px 20px 16px;display:flex;flex-direction:column;transition:.2s;min-height:220px}}
.card:hover{{border-color:#c9d3e0;box-shadow:0 10px 26px rgba(18,38,63,.08);transform:translateY(-2px)}}
.card-top{{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px}}
.card-top .tag{{font-size:9.5px;letter-spacing:.14em;color:#c8a45c;text-transform:uppercase}}
.card-top .badge{{font-size:10px;padding:2px 8px;border:1px solid #e3e8ef;color:#6b7c93;background:#fbfcfd}}
.card-top .badge.solid{{background:#12263f;border-color:#12263f;color:#fff}}
.card h3{{font-family:"Noto Serif SC","Songti SC",Georgia,serif;font-size:17px;font-weight:700;margin-bottom:8px;line-height:1.4}}
.card p{{font-size:12.5px;color:#6b7c93;line-height:1.8;flex:1}}
.card .meta{{display:flex;flex-wrap:wrap;gap:5px;margin-top:12px}}
.card .chip{{font-size:10.5px;padding:2px 8px;border:1px solid #e3e8ef;color:#4a5c74;background:#fbfcfd}}
.card .tick{{font-size:11px;color:#8a6f34;margin-top:10px;line-height:1.7}}
.card .go{{margin-top:12px;padding-top:10px;border-top:1px solid #e3e8ef;font-size:11.5px;display:flex;justify-content:space-between;align-items:center;color:#12263f}}
.card .go b{{color:#c8a45c}}
.watch{{margin-top:10px;background:#fff;border:1px solid #e3e8ef;padding:18px 20px}}
.watch h4{{font-size:12.5px;margin-bottom:8px}}
.watch p{{font-size:11.5px;color:#6b7c93;line-height:1.9}}
.watch .chips{{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}}
.watch .chips span{{font-size:11px;padding:3px 10px;border:1px dashed #d8dee7;color:#5f6b7a}}
.wtable{{width:100%;border-collapse:collapse;background:#fff;border:1px solid #e3e8ef;font-size:12px}}
.wtable th{{text-align:left;background:#12263f;color:#fff;font-weight:600;padding:9px 10px;font-size:11px;letter-spacing:.04em}}
.wtable td{{padding:10px;border-bottom:1px solid #eef2f7;vertical-align:top;line-height:1.65;color:#3c4654}}
.wtable td b{{font-size:13px}}
.wtable td:first-child,.wtable th:first-child{{width:104px;white-space:nowrap}}
.wtable td:nth-child(2),.wtable th:nth-child(2){{width:148px}}
.wtable{{table-layout:fixed}}
.wcode{{font:10.5px ui-monospace,Menlo,monospace;color:#8a6f34}}
.wsub{{display:block;font-size:11px;color:#7b8698;margin-top:2px}}
.wnote{{margin-top:10px;font-size:11.5px;color:#7b8698;line-height:1.8}}
@media(max-width:900px){{.cards{{grid-template-columns:1fr 1fr}}.wtable{{display:block;overflow:auto}}}}
.pbar{{display:flex;justify-content:space-between;align-items:center;gap:16px;background:#12263f;color:#fff;padding:18px 22px}}
.pbar b{{font-size:15px}} .pbar p{{font-size:11.5px;color:#b9c8da;margin-top:4px}}
.pbar a{{font-size:12px;color:#e8c987;white-space:nowrap;text-decoration:none}}
@media(max-width:820px){{.cards{{grid-template-columns:1fr}}.stats{{grid-template-columns:repeat(2,1fr)}}}}
</style>
</head>
<body>
<nav class="snav"><a class="brand" href="index.html">工业地图</a><span class="sep">/</span><span>产业链总览</span><span class="sp"></span><a href="picks/">标的清单</a><span class="sep">|</span><a href="versions/">历史版本</a></nav>

<header class="hero">
  <div class="wrap">
    <div class="kicker">Industrial Map · {version}</div>
    <h1>把一条产业链拆开来看</h1>
    <p class="tagline">入口先回答“现在市场在追什么”，再回答“这条链谁在哪个环节、难在哪、谁在突破哪条技术路线”。每条链都从可核对的事实开始，而不是从概念开始。</p>
    <div class="meta-row"><span class="badge solid">12 条产业链</span><span class="badge">{built} 条已深研</span><span class="badge">{brief} 条待深研</span><span class="badge">数据 2026-12-01</span></div>
  </div>
</header>

<div class="stats">
  <div class="stat"><b>12</b><span>已梳理产业链</span></div>
  <div class="stat"><b>{built}</b><span>已建完整图谱</span></div>
  <div class="stat"><b>{n}</b><span>跟踪标的</span></div>
  <div class="stat"><b>2026.12.01</b><span>当前版本</span></div>
</div>

<main class="wrap">
  <section class="section"><div class="pbar"><div><b>20 只重点标的，按 12 条链排好</b><p>只给档位、验证信号与证伪条件；估值与买点回到个股财报核对。</p></div><a href="picks/">打开标的清单 →</a></div></section>
{sections}
  <section class="section">
    <div class="sec-head"><h2>从图谱到标的：8 个可跟踪的观察点</h2><em>先用环节位置筛，再用验证信号排序；估值另算</em></div>
    <table class="wtable"><thead><tr><th>标的</th><th>链 / 环节</th><th>为什么现在看</th><th>验证信号</th><th>证伪条件</th></tr></thead><tbody>{watch_rows()}</tbody></table>
    <div class="wnote">这张表不是推荐名单。入选标准只有两条：所在环节有明确的产业增量，且未来两个季度能用订单、验收或价格验证。估值、仓位与买点不在本页结论内。</div>
  </section>

  <section class="section">
    <div class="sec-head"><h2>观察池</h2><em>方向已定、时点未定，暂不单独建链</em></div>
    <div class="watch">
      <h4>政策点名但尚未形成可跟踪订单的赛道</h4>
      <p>这些方向写在“十五五”未来产业清单里，但产业链条与上市公司收入的关系还不清晰。先记下，等工程节点或订单出现再建链。</p>
      <div class="chips"><span>6G</span><span>量子科技</span><span>脑机接口</span><span>生物制造</span><span>氢能</span><span>深海科技</span></div>
    </div>
  </section>

  <footer class="sitefoot" style="border-top:0">
    数据截至 2026-12-01；页面为研究记录，事实与假设分层，不构成投资建议。<br>
    版本 {version} · <a href="versions/" style="color:#8a6f34">查看历史版本</a> · 站点由 GitHub 仓库 IndustrialMap 维护，Netlify 自动部署。
  </footer>
</main>
</body>
</html>
"""


def build_versions(versions):
    items = ""
    for v in sorted(versions, key=lambda x: x["date"], reverse=True):
        items += f"""<div class="vrow"><div class="vdate">{v['date']}</div><div class="vbody"><h3>{v['label']}</h3><p>{esc(v['summary'])}</p><a href="{v['file']}">查看该版本入口 →</a></div></div>"""
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>历史版本 · 工业地图</title>
<style>{CSS}
.vrow{{display:grid;grid-template-columns:120px 1fr;gap:18px;padding:24px 0;border-bottom:1px solid var(--line)}}
.vdate{{font-family:"Noto Serif SC",Georgia,serif;font-size:15px;color:#8a6f34;padding-top:2px}}
.vbody h3{{font-size:14px;margin-bottom:6px}}
.vbody p{{font-size:12.5px;color:var(--muted);line-height:1.8}}
.vbody a{{display:inline-block;margin-top:8px;font-size:12px;color:#8a6f34}}
@media(max-width:820px){{.vrow{{grid-template-columns:1fr;gap:6px}}}}
</style></head>
<body>
<nav class="snav"><a class="brand" href="../index.html">工业地图</a><span class="sep">/</span><span>历史版本</span><span class="sp"></span><a href="../index.html">返回总入口</a></nav>
<header class="hero"><div class="wrap"><div class="kicker">Version History</div><h1>历史版本</h1>
<p class="tagline">每次内容更新都会保留一份当时的入口快照。快照里的链接指向当前站点，因此旧版本只有入口结构是“当时”的，链条详情以最新版为准。</p></div></header>
<main class="wrap main">
<div class="block" style="border-bottom:0">{items}</div>
<div class="note">版本文件存放于仓库 versions/ ，命名 YYYY-MM-DD.html；新增版本由 tools/build_site.py 生成。单条产业链的改动明细以 GitHub 提交记录为准。</div>
</main></body></html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="v2026.12.01")
    ap.add_argument("--date", default="2026-12-01")
    ap.add_argument("--summary", default="建立产业链总览：12 条热门链条入库，特高压为已建图谱，其余为线索层简报。")
    a = ap.parse_args()

    os.makedirs(os.path.join(ROOT, "versions"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)

    for i, c in enumerate(CHAINS, 1):
        if c["status"] == "built":
            continue
        d = os.path.join(ROOT, "chains", c["slug"])
        os.makedirs(d, exist_ok=True)
        io.open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(chain_page(c, i))

    index = build_index(a.version)
    io.open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(index)

    vpath = os.path.join(ROOT, "versions", "versions.json")
    versions = json.load(io.open(vpath, encoding="utf-8")) if os.path.exists(vpath) else []
    suffix = a.version.replace("v" + a.date.replace("-", "."), "")
    fname = a.date + suffix + ".html"
    io.open(os.path.join(ROOT, "versions", fname), "w", encoding="utf-8").write(
        index.replace("<head>", '<head>\n<base href="/">', 1))
    if not any(v["label"] == a.version for v in versions):
        versions.append(dict(label=a.version, date=a.date, file=fname, summary=a.summary))
        json.dump(versions, io.open(vpath, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    io.open(os.path.join(ROOT, "versions", "index.html"), "w", encoding="utf-8").write(build_versions(versions))

    with open(os.path.join(ROOT, "data", "chains.json"), "w", encoding="utf-8") as f:
        json.dump(CHAINS, f, ensure_ascii=False, indent=2)
    print("chains:", len(CHAINS), "versions:", len(versions))


if __name__ == "__main__":
    main()
