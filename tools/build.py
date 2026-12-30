# -*- coding: utf-8 -*-
"""生成静态网站。用法：python3 tools/build.py（只依赖标准库；Excel 由 make_xlsx.py 生成）"""
import math,re,os,html
from data import *
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
KEYS=list(SRC); 
NAV=[("index.html","总览"),("profile.html","产品画像"),("competitors.html","竞品背调"),("landscape.html","全景与客户"),("buying.html","采购指南"),("build.html","自研准备"),("sources.html","来源")]
def cite(m):
    out=[]
    for k in m.group(1).split(','):
        k=k.strip(); n=KEYS.index(k)+1
        out.append(f'<a href="sources.html#s{n}" title="{html.escape(SRC[k][1])}">{n}</a>')
    return '<sup class="c">['+','.join(out)+']</sup>'
def C(t): return re.sub(r'\{\{([\w, ]+)\}\}',cite,t)
def table(head,rows,cls="",first=True):
    h=''.join(f'<th scope="col">{x}</th>' for x in head)
    b=''
    for r in rows:
        b+='<tr>'+''.join((f'<th scope="row">{x}</th>' if i==0 and first else f'<td>{x}</td>') for i,x in enumerate(r))+'</tr>'
    return f'<div class="tw" tabindex="0" role="region" aria-label="表格，可横向滚动"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'
def page(f,title,desc,body):
    nav=''.join(f'<a href="{u}"{" aria-current=page" if u==f else ""}>{n}</a>' for u,n in NAV)
    doc=f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="stylesheet" href="assets/style.css"></head>
<body><a class="skip" href="#main">跳到正文</a>
<header class="top"><div class="w"><a class="brand" href="index.html">SFC / HPLC 装备研究</a><nav aria-label="主导航">{nav}</nav></div></header>
<main id="main" class="w">{C(body)}</main>
<footer><div class="w"><p>数据检索于 2026 年 12 月 30 日。参数以厂家正式报价与技术协议为准。标为“判断”或“建议值”的内容为本研究推断，不是厂家数据。</p></div></footer>
<script src="assets/app.js"></script></body></html>'''
    open(os.path.join(ROOT,f),'w',encoding='utf-8').write(doc)
# ---------- 流量全景图 ----------
LO,HI=0.5,4000
def x(v): return (math.log10(v)-math.log10(LO))/(math.log10(HI)-math.log10(LO))*100
def flowmap():
    ticks=[1,5,20,50,150,350,1000,3000]
    ax=''.join(f'<span style="left:{x(t):.2f}%">{t}</span>' for t in ticks)
    grid=''.join(f'<i style="left:{x(t):.2f}%"></i>' for t in ticks)
    rows='';last=None
    for v,m,tier,o,lo,hi,pr,col,feat,src,note in P:
        if tier!=last: rows+=f'<div class="fg">{tier}</div>'; last=tier
        k='cn' if o=='国产' else 'im'
        unit='g/min' if note=='g/min' else 'mL/min'
        rng=f'{lo:g}–{hi:g} {unit}' if lo else f'最高 {hi:g} {unit}'
        if tier=='分析型': rng=f'最高 {hi:g} {unit}'
        bar=f'<b class="{k}" style="left:{x(lo):.2f}%;width:{x(hi)-x(lo):.2f}%"></b>' if lo else ''
        rows+=f'<div class="fr" tabindex="0" data-tip="{html.escape(v+" "+m)}｜{rng}｜压力 {pr}{" bar" if pr[0].isdigit() else ""}｜柱 {col}"><span class="fn">{v} <em>{m}</em></span><span class="ft">{grid}{bar}<u class="{k}" style="left:{x(hi):.2f}%"></u></span><span class="fv">{hi:g}</span></div>'
    return f'''<figure class="flow" aria-label="SFC 产品流量全景图">
<div class="lg"><span><b class="im"></b>进口品牌</span><span><b class="cn"></b>国产（汉邦）</span><span>圆点为最大流量，横条为公布的工作范围；只有圆点表示下限未公布</span></div>
<div class="fa"><span></span><div class="axis">{ax}</div><span>最大</span></div>{rows}
<p class="note">横轴为总流量（mL/min，对数刻度）。Novasep 原始单位为 g/min，仅供数量级比较。各厂口径不同：有的为 CO2 泵流量，有的为含改性剂总流量。</p></figure>'''
def market():
    r='';mx=20
    for n,lo,hi,y,k in MK:
        lab=f'{lo:g}–{hi:g}' if lo else f'{hi:g}'
        r+=f'<div class="mr"><span>{n}{{{{{k}}}}}</span><span class="mt"><b style="width:{hi/mx*100:.1f}%"></b></span><span class="mv">{lab} 亿美元<em>{y}</em></span></div>'
    return f'<figure class="mk" aria-label="六家机构的 SFC 市场规模估计">{r}</figure>'
def chain(items): return '<ol class="chain">'+''.join(f'<li class="{c}"><strong>{a}</strong><span>{b}</span></li>' for a,b,c in items)+'</ol>'
def dl(items): return '<dl class="kv">'+''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a,b in items)+'</dl>'
def head(h,p): return f'<div class="ph"><h1>{h}</h1><p>{p}</p></div>'

# ================= 总览 =================
page("index.html","SFC / HPLC 装备研究：总览","SFC 与 HPLC 产品画像、竞品、全景图、采购与自研准备",
head("SFC 该买哪一档，值不值得自己做","本研究覆盖 21 个 SFC 型号、对照用 HPLC、公开招标价格、客户线索、文献与专利，用来支持两件事：采购一台分析型和一台制备型 SFC，以及判断公司是否进入 SFC 装备。")+
'''<section><h2>先看结论</h2>
<ol class="find">
<li><h3>SFC 补 HPLC 的位，不取代 HPLC</h3><p>SFC 最适合手性拆分、异构体和中低极性小分子纯化。强极性、水溶性大分子和法定方法仍以 HPLC 为主。一家药企的经验是约 80% 的提交化合物用制备 SFC 纯化，其余约 20% 仍靠反相 HPLC{{lcgc}}。</p></li>
<li><h3>采购：分析型买筛选能力，制备型买回收率</h3><p>建议分析型从 400–600 bar 级的三家进口品牌中实样比选；制备型首台选 20–30 mm 柱、150–250 mL/min 这一档，并把汉邦放进比选。规划预算分别约 60–120 万元和 100–200 万元（判断，见<a href="buying.html#budget">价格证据</a>）。</p></li>
<li><h3>自研：技术上可切入，市场上偏小</h3><p>汉邦在上市问询中估计，国内制备型 SFC 每年不超过 1 亿元{{hbipo1}}。如果自研，建议从 150–200 mL/min 制备型切入，用背压稳定性、回收率和软件做差异，并设停止条件，不建议一开始就投整机量产。</p></li>
<li><h3>现有市场规模报告不能直接用于立项</h3><p>六家机构对全球 SFC 市场的估计从约 0.7 亿到 18 亿美元，相差十几到二十多倍。立项应以自下而上的客户台数调查为准。</p></li>
</ol></section>
<section><h2>SFC 产品全景：按流量看，谁在哪一档</h2><p class="lead">分析型由进口品牌占据；汉邦的六个标准型号从 20 覆盖到 2500 mL/min。20–30 mm 柱这一档（150–250 mL/min）品牌最多，竞争也最直接。</p>'''+flowmap()+'''</section>
<section><h2>重点对象与推广方向</h2>'''+table(["","现在就做","1–3 年","3–5 年"],[
("产品对象","手性药物与中间体；非手性小分子纯化","脂质、天然产物、亚硝胺、PFAS","多肽与寡核苷酸；公斤级以上连续分离"),
("客户","CRO/CDMO、药企药化与工艺部门","药检与药企 QC、环境与食品检测、高校平台","商业化原料药、营养与特种化学品工厂"),
("推广抓手","用客户样品做 HPLC/SFC 并行对比","等待 USP 通则落地，提前做方法包","以回收 CO2 的工业装置和工艺服务切入"),
])+'''<p><a class="more" href="landscape.html">查看客户优先级与证据</a></p></section>
<section><h2>接下来需要您确认的三件事</h2><ul class="plain"><li><strong>主要样品是什么。</strong>手性小分子占比越高，SFC 越值得先买。</li><li><strong>单批要多少克。</strong>毫克到十克选 10–20 mm 柱，十克到公斤选 30 mm 柱，公斤级以上再看 50 mm 柱。</li><li><strong>自研的目的。</strong>是对外销售、内部降本，还是作为分离服务的一部分，三者的投入上限完全不同。</li></ul></section>''')

# ================= 产品画像 =================
page("profile.html","产品画像：SFC 与 HPLC","SFC 与 HPLC 的原理、能力、适用对象与边界",
head("产品画像","SFC 用高压 CO2 加少量有机溶剂作流动相；HPLC 用水或有机溶剂。两者共用不少硬件和色谱柱概念，但适用样品不同。")+
'''<section><h2>两类产品的基本画像</h2>'''+table(["维度","SFC","HPLC"],[
("流动相","CO2 通常占 60% 以上，加甲醇、乙醇或异丙醇等","反相：水加乙腈/甲醇；正相：正己烷/庚烷加醇"),
("最擅长","对映体、非对映体、位置异构体，中低极性小分子","覆盖面最广：极性分子、离子、肽、蛋白、法定检验"),
("速度","非手性纯化平均约快 3 倍（对反相 HPLC，单一药企经验）{{lcgc}}","速度受黏度与压降限制"),
("有机溶剂","对手性 HPLC 平均少 60–70%；对反相 HPLC 约少 20%{{lcgc}}","制备规模溶剂与旋蒸负担大"),
("馏分后处理","CO2 挥发，剩余小体积醇，干燥快","反相馏分含水，需冻干或长时间浓缩"),
("分析型压力","400–660 bar{{upc2,ag,shuc}}","国产常规机型 45–62 MPa{{acchrom,elite}}；UHPLC 更高"),
("方法稳健性","对密度、压力和仪器结构敏感，跨品牌转移需专门验证{{xfer}}","成熟，药典方法多"),
("合规","USP 正在起草 SFC 通则，编号未定{{usp}}","USP &lt;621&gt; 等体系完备"),
("主要新增部件","CO2 泵、预冷、背压阀、气液分离器","无"),
("公开价格参考","国内采购预算 64.5–90 万元{{fzu,fudan}}","Agilent 1260 单价约 24.5 万元（2019 年 4 台批量）{{fd19}}"),
])+'''</section>
<section><h2>一台制备型 SFC 由什么组成</h2>'''+chain([("CO2 供气","钢瓶、杜瓦或储罐",""),("预冷","5–10 ℃ 保持液态",""),("CO2 泵","压缩性补偿","hot"),("改性剂泵","5–50% 醇类",""),("混合与进样","叠层进样",""),("柱与柱温箱","4.6–200 mm",""),("高压检测","UV/DAD、MS",""),("自动背压阀","100–200 bar","hot"),("气液分离","回收率关键","hot"),("馏分收集","瓶或分离罐","")])+'''<p>橙色三项是 SFC 与 HPLC 差别最大的部件。CO2 降压时体积可膨胀约 500 倍，形成的气溶胶可带走 20–30% 产品{{frac}}，因此气液分离器的设计直接决定回收率。</p></section>
<section><h2>适用对象：先看样品，再选技术</h2>'''+table(["样品","首选","理由与注意"],[
("手性小分子、对映体拆分",'<span class="tag g">SFC 首选</span>',"FDA 2013–2022 年批准的小分子新药中，单一对映体占 56–62%{{chiral}}，需求稳定"),
("异构体、结构类似物",'<span class="tag g">SFC 首选</span>',"与反相 HPLC 选择性互补，适合解决共流出"),
("中低极性药化中间体",'<span class="tag g">SFC 优先试</span>',"大批量样品周转快；仍需保留反相 HPLC 兜底"),
("脂质、脂溶性维生素、萜类、甾醇",'<span class="tag g">SFC 适合</span>',"文献中单柱 8 分钟分析 121 种甘油三酯{{food}}"),
("酸碱性化合物",'<span class="tag y">可做，需优化</span>',"需加添加剂。胺类可能与 CO2 和甲醇形成碳酸盐，曾导致下游酰胺化收率异常低{{salt}}"),
("极性环境污染物、超短链 PFAS",'<span class="tag y">SFC-MS 有潜力</span>',"已用于 15 国污水与德国地下水筛查{{pfas,gw}}，仍以研究方法为主"),
("多肽、寡核苷酸",'<span class="tag y">研究阶段</span>',"水和 TFA 对保留影响大{{pep}}；生产级纯化目前仍以液相为主"),
("在醇/CO2 中难溶的化合物",'<span class="tag r">优先 HPLC</span>',"实例：一种化合物 SFC 在 3 cm 柱上每针仅 150 mg 且堵塞筛板，改用正相 HPLC 后完成 900 g{{case}}"),
("蛋白、抗体、强离子型生物分子",'<span class="tag r">HPLC/FPLC</span>',"需要水相缓冲体系，不建议用 SFC"),
])+'''</section>
<section><h2>放大时差多少：两个公斤级案例</h2>'''+table(["指标","案例一：正相 HPLC","案例二：SFC"],[
("批量","900 g 消旋体","2.5 kg 消旋体"),("柱","250 × 110 mm","250 × 50 mm"),("产率（每千克手性填料每天）","0.9 kg","5.7 kg"),("溶剂消耗","0.83 m³/kg","0.07 m³/kg"),("光学纯度 / 收率","98.2% / 98%","99.9% / 96%"),
])+'''<p>数据来自同一团队{{case}}，但两个案例是不同化合物，不能当作严格的同样品对比。它说明的是：化合物合适时 SFC 优势很大，不合适时应果断改用 HPLC。</p></section>
<section><h2>“绿色”要说准确</h2><p>SFC 减少有机溶剂和旋蒸能耗，这一点证据充分。但一项 2009 年的生命周期研究发现，在工厂边界内制备 HPLC 多消耗约 29% 资源，而把液态 CO2 的生产和供能算进去后，SFC 反而多 34.3%{{lca}}。对外宣传应写“减少有机溶剂”，不要笼统写“全生命周期更低碳”。</p></section>''')

# ================= 竞品 =================
rows=''
for v,m,tier,o,lo,hi,pr,col,feat,src,note in P:
    f=f'{hi:g}'+(' g/min' if note=='g/min' else '')
    rows+=f'<tr data-t="{tier}" data-o="{o}"><th scope="row">{v}<br><em>{m}</em></th><td>{tier}</td><td>{o}</td><td class="n" data-v="{hi}">{f}</td><td>{pr}</td><td>{col}</td><td>{feat}</td><td>{{{{{src}}}}}</td></tr>'
tiers=["全部"]+list(dict.fromkeys(p[2] for p in P))
comp=f'''<div class="ctl"><div role="group" aria-label="按定位筛选">{''.join(f'<button type="button" data-f="{t}" aria-pressed="{"true" if t=="全部" else "false"}">{t}</button>' for t in tiers)}</div><label><input type="checkbox" id="cn"> 只看国产</label><span id="cnt" aria-live="polite"></span></div>
<div class="tw" tabindex="0" role="region" aria-label="竞品参数表，可横向滚动"><table id="cmp" class="wide"><thead><tr><th>厂商 / 型号</th><th>定位</th><th>产地</th><th>最大流量<br>mL/min</th><th>最高压力 bar</th><th>柱内径</th><th>特点</th><th>来源</th></tr></thead><tbody>{rows}</tbody></table></div>'''
page("competitors.html","竞品背调","SFC 与对照 HPLC 竞品参数、企业判断与价格",
head("竞品背调","分析型市场由 Agilent、Waters、Shimadzu、JASCO 竞争；制备型多了 BUCHI、Teledyne、PIC 与汉邦；工业级公开可查的主要是汉邦和 Novasep 体系。")+
'<section><h2>SFC 型号参数表</h2>'+comp+'''<p class="note">“最大流量”按厂家公开值，口径可能是 CO2 泵流量或总流量。Waters 两款机型的规格表与 FAQ 压力数字不一致，本表取规格表；采购时要求厂家书面确认。</p></section>
<section><h2>主要厂商判断</h2><div class="co">'''+''.join(f'<article><h3>{a}</h3><p><strong>强项</strong> {b}</p><p><strong>要核实</strong> {c}</p></article>' for a,b,c in [
("Waters","SFC 产品线最完整，分析、制备、质谱和软件可成套；停掉 SFE 时明确保留 UPC2 与制备 SFC{{wsfe}}。","2026 年 2 月完成与 BD 相关业务合并{{wbd}}，请确认国内 SFC 工程师配置与备件承诺；UPC2 最高 413 bar，低于另两家。"),
("Agilent","600 bar，5 mL/min；可与 UHPLC 共用一套硬件，适合一机两用{{agh}}。","产品页只见分析型，制备 SFC 需另选厂家，方法放大要跨品牌验证。"),
("Shimadzu","标称压力最高（66 MPa）；可在线 SFE-SFC-MS；制备型有自有的 LotusStream 分离器{{shuc,shprep}}。","96.7% 回收率来自 1% 芳樟醇，请用自有样品复测。"),
("JASCO","检测器选择多，圆二色检测对手性归属有用；CO2 泵免冷水机{{jana}}。","公开页面未给最高压力，国内服务网点需询价时确认。"),
("BUCHI（Sepiatec）","SFC-50/250/660 三档清楚，台式、常压收集、400 bar{{buchi}}。","50 与 250 型无 CO2 回收；250 型不支持分析柱方法开发，需另配分析型。"),
("Teledyne","界面沿用快速纯化设备习惯，易上手；公开了 CO2 供气要求{{tele}}。","背压范围只有 100–160 bar，确认是否覆盖您的方法。"),
("汉邦科技","2012 年做出样机，2019–2020 年起多型号销售{{hbipo2}}；客户包括恒瑞、药明康德、正大天晴{{hbipo1}}；大流量与定制能力强。","官网标准型号压力上限 200–250 bar，低于进口制备机的 300–414 bar；分析型缺少高压机型。问询文件的对比表中出现过更高的耐压数值，以技术协议为准。"),
("Novasep 体系","历史上有 600–3000 g/min 工业级 SFC{{hbipo2}}。","设备业务已归 Sartorius，现有页面未列出 SFC{{sartorius}}，不宜当作现货选项。"),
])+'''</div></section>
<section><h2>一条 1058 万元的线索</h2><p>2022 年合全药业向汉邦采购 1140.31 万元，其中 SFC-SEP2500 占 92.82%，折合约 1058 万元，毛利率 75.63%{{hbipo2}}。披露文件称其为定制化产品，台数没有写明。对比“国内制备型 SFC 每年不超过 1 亿元”的估计{{hbipo1}}，可以推测工业级单笔金额和毛利高，但年订单数量有限。</p></section>
<section><h2>HPLC 对照组</h2>'''+table(["产品","流量 mL/min","压力","价格线索"],[
("Agilent 1260 Infinity II（分析）","0.001–10","未在公告中列出","24.475 万元/台（2019，4 台）{{fd19}}"),
("Agilent 1260 Infinity II（半制备）","未列出","未列出","44.1 万元/套（2021）{{fd21}}"),
("Agilent 1290 Infinity II 制备","1–200","20–600 bar","面议{{agprep}}"),
("华谱科仪 S6000","0.001–10","45 / 62 MPa","面议{{acchrom}}"),
("依利特 EClassical 3100","0.001–10","45 MPa","面议{{elite}}"),
])+'''<p>国产 HPLC 已有成熟供应，SFC 国产供应则集中在汉邦一家：汉邦在 2025 年 2 月披露的文件中称自己是国内唯一实现 SFC 装备商业化的厂家{{hbipo1}}。这是企业自述，且天津兰博等也在销售 PICLab 系列{{rank}}，后者的制造归属未能核实。</p>
<p>汉邦 2023 年在国内生产级小分子液相设备中份额为 39.2%，居首；在整体液相设备中约 12.7%，次于 Agilent 的 23.2%{{hbipo1}}。2025 年上半年色谱仪中标金额中，进口占 72.68%{{gbg}}。</p></section>''')

# ================= 全景 =================
page("landscape.html","全景与客户","SFC 行业全景、市场规模、客户画像与推广方向",
head("全景与客户","谁在供货，谁在使用，钱花在哪一段，以及未来几年应该向哪里推广。")+
'''<section><h2>产业全景图</h2><div class="pan">
<div><h3>上游部件与耗材</h3><ul><li>液态 CO2 与供气工程</li><li>高压泵、阀、传感器</li><li>检测器、流通池、质谱</li><li>手性柱与填料：Chiralpak、Chiralart、Lux 等{{case}}</li></ul></div>
<div><h3>分析型整机</h3><ul><li>Agilent</li><li>Waters</li><li>Shimadzu</li><li>JASCO</li><li class="gap">空位：国产 400 bar 以上机型</li></ul></div>
<div><h3>制备型整机</h3><ul><li>Waters、Shimadzu、JASCO</li><li>BUCHI、Teledyne、PIC</li><li>汉邦 Lab150 / SEP350 / 600</li><li class="gap">空位：国产高回收率台式机型</li></ul></div>
<div><h3>工业级与连续</h3><ul><li>汉邦 SEP1000 / 2500</li><li>汉邦 SFC-SMB 80/100/200{{hbipo2}}</li><li>Novasep 存量设备</li></ul></div>
<div><h3>使用方</h3><ul><li>CRO / CDMO</li><li>药企研发与工艺</li><li>高校与科研平台</li><li>检测、食品、环境</li></ul></div>
<div><h3>规则与影响者</h3><ul><li>USP 等药典机构</li><li>制药 SFC 专家群体</li><li>安全与职业健康监管</li></ul></div>
</div><p class="note">“空位”是根据公开产品页作出的判断，不代表市场上完全没有在研产品。</p></section>
<section><h2>市场规模：公开数字相差十几到二十多倍</h2>'''+market()+'''<p>差异大到不可能只由增长假设造成，更可能是统计口径不同，例如是否计入色谱柱、服务甚至整个相关仪器。Mordor 的报告内部也不自洽：分析型年增 4.26%、制备型 4.62%，合计却是 4.71%{{mordor}}。</p>
<p><strong>建议采用的锚点：</strong>国内制备型 SFC 每年不超过 1 亿元，来自最大国产厂家的自述{{hbipo1}}。它同样只是企业凭市场经验的估计，但直接针对国内制备型，且写在上市审核文件中。立项前仍要用客户访谈验证。</p>
<p><strong>近期信号：</strong>汉邦 2025 年报称，CRO 手性分离需求恢复带动 SFC 订单增长，但没有给出金额{{hbar}}。</p></section>
<section><h2>客户人群与优先级</h2>'''+table(["优先级","客户","他们要解决什么","适合产品","公开证据"],[
('<span class="tag g">第一</span>',"CRO / CDMO","大量手性样品、交期、溶剂成本","筛选用分析型 + 多台 150–350 mL/min 制备型；头部客户用工业级","药明康德年纯化能力 50 万个样品{{wuxi}}；合全有 3 套 SFC，柱 10–15 cm{{sta}}；睿智做过 GMP 条件下多公斤级{{cp}}"),
('<span class="tag g">第一</span>',"药企药化与工艺部门","当天拿到毫克到百克纯品","分析型-MS + 20–30 mm 制备型","Merck 用一台分析型 SFC 完成方法、微量纯化和纯度确认{{merck}}"),
('<span class="tag y">第二</span>',"高校与科研平台","一机多用、易维护、预算有限","半制备一体机","复旦 90 万元、福州大学 64.5 万元预算{{fudan,fzu}}"),
('<span class="tag y">第二</span>',"药企 QC 与药检","杂质、异构体、亚硝胺","合规型分析 SFC","21 家实验室跨三品牌研究{{lab21}}；USP 通则起草中{{usp}}"),
('<span class="tag y">第二</span>',"环境、食品、反兴奋剂检测","极性与脂溶性目标物同测","SFC-MS/MS","PFAS、地下水与食品文献{{pfas,gw,food}}"),
('<span class="tag n">第三</span>',"天然产物、营养与香精企业","高附加值单体","制备型至工业级","有应用与案例，但需逐个核算单位成本"),
],"",False)+'''</section>
<section><h2>未来推广方向</h2><div class="dir">
<article><h3>现在：用样品换信任</h3><p>主打手性拆分与难分离异构体。向客户收 3 个真实样品，5 个工作日内给出 HPLC 与 SFC 的产率、溶剂、回收率对比。一次对比比样本册更有说服力。</p></article>
<article><h3>现在：非手性高通量纯化</h3><p>面向药化部门，强调周转时间。关键是质谱触发收集和多柱筛选，而不是更高流量。</p></article>
<article><h3>1–3 年：合规分析</h3><p>USP 于 2026 年 4 月发布 SFC 通则大纲，意见征集到 5 月 28 日截止{{usp}}。通则正式发布前，可先开发手性杂质和亚硝胺方法包；已有研究在 4 分钟内分离 16 种亚硝胺{{nitro}}。</p></article>
<article><h3>1–3 年：环境与食品</h3><p>超短链 PFAS、脂质组是 SFC-MS 有差异的方向。需要与质谱厂家或检测机构合作，单卖 SFC 主机难以成交。</p></article>
<article><h3>3–5 年：多肽与寡核苷酸</h3><p>文献活跃，但保留机理和溶解性仍在研究{{pep}}。只做合作课题，不写进首代产品的销售承诺。</p></article>
<article><h3>3–5 年：工业级与连续 SFC</h3><p>单笔金额高，但客户少、工程责任重。以“设备加工艺包”进入，不建议备货生产。</p></article>
</div></section>
<section><h2>不宜使用的宣传说法</h2><ul class="plain"><li><strong>“二氯甲烷禁令会逼客户换 SFC”。</strong>美国 2024 年的二氯甲烷规则已在 2026 年 9 月被法院撤销{{epa}}。</li><li><strong>“全生命周期更环保”。</strong>证据不一致{{lca}}。</li><li><strong>“完全替代 HPLC”。</strong>客户很容易拿难溶样品证伪。</li></ul></section>''')

# ================= 采购 =================
page("buying.html","采购指南：分析型与制备型 SFC","选型、预算、技术协议、评分与验收",
head("采购指南","先定样品和批量，再定柱径和流量，最后比较品牌。供应商实样测试的结果应占主要分量。")+
'''<section><h2>推荐方案</h2><div class="two">
<article><h3>分析型：筛选与放大依据</h3>'''+dl([("建议档位","400–600 bar，4–5 mL/min，4.6 mm 柱"),("必须有","6 柱位以上与多改性剂自动切换、DAD、质谱接口"),("比选对象","Agilent 1260 III、Waters UPC2、Shimadzu Nexera UC；JASCO 作备选"),("规划预算","60–120 万元，不含质谱（判断）"),("怎么选","已有同品牌 CDS 和 LC 的，优先考虑同品牌；需要 LC 兼用，看 Agilent 混合机；需要在线萃取，看 Shimadzu")])+'''</article>
<article><h3>制备型：首台 20–30 mm 柱</h3>'''+dl([("建议档位","150–250 mL/min，300 bar 以上"),("必须有","叠层进样、实测回收率 ≥ 95%、四项安全联锁"),("比选对象","Waters Prep 150、Shimadzu UC Prep、BUCHI SFC-250、Teledyne ACCQPrep、汉邦 Lab150"),("规划预算","100–200 万元（判断）"),("怎么选","样品多而每个量少，看自动进样与质谱触发；样品少而每批量大，看叠层进样和分离罐")])+'''</article></div>
<p><strong>如果只能先买一台：</strong>以日常拿到纯品为目的，可选能装 4.6 mm 到 16–20 mm 柱的半制备一体机，例如 BUCHI SFC-50 或 JASCO 半制备型。以建立方法为目的，先买分析型。</p>
<p><strong>如果还要服务于自研：</strong>制备型优先选能导出压力、流量、阀位原始数据的机型，并在合同中确认数据导出权限。不要以拆解为目的采购仍在保修期的设备，也不要复制受专利保护的结构。</p></section>
<section id="calc"><h2>制备规模估算器</h2><p>按柱截面积放大分析方法，估算流量、日产量与 CO2 用量。所有输入都可修改。</p>
<form class="calc" onsubmit="return false"><div class="in">
<label>分析柱内径 mm<input id="d1" type="number" value="4.6" step="0.1" min="1"></label>
<label>分析流量 mL/min<input id="f1" type="number" value="4" step="0.1" min="0.1"></label>
<label>制备柱内径 mm<select id="d2"><option>10</option><option>20</option><option selected>30</option><option>50</option><option>100</option></select></label>
<label>改性剂比例 %<input id="mod" type="number" value="20" min="1" max="60"></label>
<label>每针上样 g<input id="inj" type="number" value="0.6" step="0.1" min="0.001"></label>
<label>叠层周期 min<input id="cyc" type="number" value="2.6" step="0.1" min="0.1"></label>
<label>每天运行 h<input id="hrs" type="number" value="8" min="1" max="24"></label>
<label>批量 g<input id="bat" type="number" value="500" min="0.01"></label>
<label>CO2 单价 元/kg<input id="pc" type="number" value="3" step="0.1" min="0"></label>
<label>改性剂单价 元/L<input id="ps" type="number" value="10" step="0.5" min="0"></label></div>
<div class="out" id="out" aria-live="polite"></div></form>
<p class="note">默认上样量 0.6 g 取自文献中 250 × 30 mm 柱的案例{{case}}；CO2 与改性剂单价为占位假设，请换成当地报价。液态 CO2 密度按 0.9 g/mL 计。用同一文献的 50 mm 柱案例回算，得到总质量流量约 415 g/min，文献实际为 450 g/min，偏差约 8%。只用于选档，不能代替放大试验。</p></section>
<section id="budget"><h2>价格证据</h2>'''+table(["对象","金额","性质与时间"],[
("福州大学，进口分析型 SFC","64.5 万元","采购预算，2022-06{{fzu}}"),
("复旦大学，4–16 mm 柱半制备 SFC","90 万元；限价 88.2 万元","采购预算，2025-09{{fudan}}"),
("汉邦 SFC-Lab20","65–80 万元","平台参考价，非成交价{{hb20}}"),
("汉邦 NS8030 制备型","100–200 万元","平台参考价{{rank}}"),
("JASCO SFC-4000","30–50 万元","平台参考价，明显低于同类预算，可能不含完整配置{{rank}}"),
("Shimadzu LC/SFC 切换系统","80–100 万元","平台参考价{{rank}}"),
("汉邦 SFC-SEP2500 工业级","约 1058 万元","销售额推算，台数未披露，2022{{hbipo2}}"),
("完整 SFC 配置（全球口径）","20–40 万美元","市场报告估计{{mordor}}"),
])+'''<p>没有找到 150–350 mL/min 进口制备型在国内的公开成交价，因此制备型预算是由国产参考价和复旦的预算外推的判断。请以三家以上正式报价修正。</p></section>
<section><h2>技术协议建议条款</h2><p>以下数值是建议起始值，应在实样测试后再写入合同。</p>'''+table(["适用","要求","验证方式"],URS)+'''</section>
<section><h2>评分权重</h2>'''+table(["维度","分析型 %","制备型 %","打分方法"],SCORE)+'''</section>
<section><h2>隐性成本与场地</h2><ul class="plain">
<li><strong>CO2 用量。</strong>4.6 mm 柱、3–5 mL/min 时约 2.5–4 g/min，35 kg 钢瓶可用约 5–27 天{{agco2}}。30 mm 柱制备机每小时约用 7 kg，应评估杜瓦或集中供气。</li>
<li><strong>供气条件。</strong>以 Teledyne 为例，入口需 55–140 bar、3–10 ℃{{tele}}，通常要配冷水机，确认是否在报价内。</li>
<li><strong>通风与报警。</strong>CO2 比空气重，会在低处聚集。我国限值为时间加权平均 9000 mg/m³、短时间接触 18000 mg/m³{{gbz}}。厂家安全文件要求在主机和气瓶区装 CO2 监测，5000 ppm 报警{{telesafe}}。</li>
<li><strong>色谱柱。</strong>手性柱需要多支才能筛选，首年应单列预算。</li>
<li><strong>CO2 回收。</strong>实验室制备型通常不必买。综述指出液态 CO2 成本低于回收能耗，且回收气中会残留 3–4% 改性剂{{frac}}。</li>
<li><strong>跨品牌方法转移。</strong>不同品牌的进样方式、死体积和压力控制不同，会改变选择性{{xfer}}。分析型与制备型不同品牌时，把放大验证写进合同。</li></ul></section>
<section><h2>验收清单</h2>'''+table(["阶段","动作","通过标准"],ACC)+'''</section>
<section><h2>八周采购节奏</h2><ol class="steps"><li><strong>第 1 周</strong> 选定 5 个代表样品，至少含 1 个手性、1 个碱性、1 个难溶。</li><li><strong>第 2 周</strong> 向 4–5 家发技术需求与样品保密协议。</li><li><strong>第 3–5 周</strong> 盲样测试，要求返回原始数据和回收产品。</li><li><strong>第 6 周</strong> 复测纯度与回收率，访问一家同型号在用客户。</li><li><strong>第 7 周</strong> 评分、比价、谈五年维保。</li><li><strong>第 8 周</strong> 技术协议定稿并确认场地改造。</li></ol>
<p><a class="more" href="downloads/SFC采购与自研工作簿.xlsx" download>下载工作簿：参数表、自动计算的评分表、技术协议、验收与自研任务</a></p></section>''')

# ================= 自研 =================
page("build.html","自研 SFC 装备准备","产品定义、模块、专利、合规、路线与停止条件",
head("自研 SFC 装备准备","结论是有条件推进：先做需求验证和两个关键部件，再决定是否做整机。")+
'''<section><h2>为什么不建议直接做整机</h2><ul class="plain">
<li><strong>国内市场小。</strong>制备型每年不超过 1 亿元{{hbipo1}}。即使拿到 10%，年收入也不到 1000 万元，要支撑研发、注册与服务团队比较吃力。</li>
<li><strong>对手已经占位。</strong>汉邦有十余年积累和头部客户{{hbipo2}}，进口品牌在分析型上有软件与合规优势。</li>
<li><strong>但仍有空间。</strong>福州大学 2022 年的进口论证写明“国内没有商品化的”产品{{fzu}}，而汉邦早已在售。这说明国产 SFC 在高校端认知很弱，或性能没有对上需求。</li></ul></section>
<section><h2>首代产品定义（建议）</h2>'''+dl([("目标客户","中型 CRO、药企药化纯化组、有分离业务的 CDMO"),("产品形态","台式制备型 SFC，20–30 mm 柱"),("流量与压力","总流量 20–200 mL/min，系统 400 bar"),("主打卖点","实测回收率 ≥ 95%、背压波动 ≤ ±1 bar、中文放大向导"),("首代不做","600 bar 分析型、CO2 回收、GMP 生产型、多肽专用机"),("目标售价","80–130 万元，低于同档进口并贴近国产参考价（判断）"),("对标","Teledyne ACCQPrep、BUCHI SFC-250、Waters Prep 150、汉邦 Lab150")])+'''</section>
<section><h2>模块拆解与自制策略</h2>'''+table(["模块","作用","目标值（建议）","自制或外购","风险","验证重点"],MOD)+'''<p>资源应集中在背压阀、气液分离和控制软件。CO2 泵的压缩性补偿算法也要掌握，泵头首代可以外购。</p></section>
<section><h2>专利初筛</h2>'''+table(["专利","保护内容","状态（公开页面）","对设计的影响"],[
("US6413428B1{{p2}}","高压腔室内置收集容器","页面显示已到期","可研究，但工艺已较旧"),
("US6648609B2{{p3}}","泵作压力源，加精密节流孔","页面显示已到期","可作低成本供液参考"),
("US8419936B2{{p1}}","步进电机驱动、内体积小于 10 µL 的低噪声背压阀","页面显示有效，2010 年申请","背压阀设计重点规避对象"),
("US10399031{{p7}}","动态阀后接静态阀，避免冻堵","2012 年优先权，状态未核实","两级降压方案需检索"),
("US9205350B2{{p4}}","加热、常压单级气液分离与滴流器","页面显示有效","常压收集设计重点核查"),
("US9649576{{p5}}","导流板加速、液滴贴壁的分离器","2012 年优先权，状态未核实","收集器设计需检索"),
("EP3961210A1{{p6}}","喷嘴与挡板式分离器","2017 年优先权，状态未核实","收集器设计需检索"),
("CN204734986U{{p8}}","汉邦三级旋流分离器","实用新型，2015-06-23 申请","实用新型保护期 10 年，按申请日推算 2025 年 6 月已满，仍需核实"),
])+'''<p>这只是用于指导设计的初筛，不构成自由实施（FTO）意见。Waters 仅 UPC2 一款就列出 13 件美国专利{{p9}}。结构冻结前应委托专利代理机构检索中国、美国和欧洲同族。</p></section>
<section><h2>合规准备</h2><ul class="plain">
<li><strong>压力容器。</strong>TSG 21—2016 适用于同时满足以下三项的容器：工作压力 ≥ 0.1 MPa；容积 ≥ 0.03 m³ 且内直径 ≥ 150 mm；盛装气体、液化气体或温度达到标准沸点的液体{{tsg}}。实验室级柱和小分离罐通常低于容积门槛，工业级分离罐和 CO2 储罐很可能落入范围，需特种设备机构确认。2025 年已公开修订稿，请核对现行版本。</li>
<li><strong>电气与防爆。</strong>按实验室电气设备安全标准设计；使用醇类与正己烷的区域另做防爆评估。具体标准编号与现行版本由检测机构确认。</li>
<li><strong>CO2 安全。</strong>设计泄漏监测、排风联锁和断电泄压，以 GBZ 2.1 限值为底线{{gbz}}。</li>
<li><strong>软件。</strong>从首版起记录审计日志。若面向药企 QC 或 GMP，需补齐计算机化系统验证文件。</li></ul></section>
<section><h2>路线图与停止条件</h2>'''+table(["阶段","时间","主要工作","通过才继续"],[
("0 需求验证","第 1–2 个月","访谈 15 家以上潜在客户；统计现有台数、年预算、换机原因","至少 5 家愿意寄样，3 家给出可接受价格"),
("1 标杆与部件","第 3–6 个月","用采购的制备机建立基线；做背压阀和分离器样件","三种样品回收率 ≥ 95%；60 分钟压力波动 ≤ ±1 bar"),
("2 工程样机","第 7–12 个月","集成 200 mL/min 样机、控制软件、安全联锁；完成 FTO","连续运行 200 小时；无高风险专利障碍"),
("3 客户试用","第 13–18 个月","2–3 家客户现场试用，收集真实样品数据","至少 2 家付费或签采购意向"),
("4 小批量","第 19–24 个月","5–10 台试产、供应链、服务体系","毛利与服务成本达到公司要求"),
])+'''<p>时间为判断，假设已有高压流体、控制软件和色谱应用三类人员。任一阶段未达标就停止或转为只做部件。</p></section>
<section><h2>三种进入方式</h2>'''+table(["方式","投入","好处","风险","适合"],[
("代理或贴牌整机","低","快速接触客户","利润与技术受制于人","没有流体硬件团队"),
("先做关键部件或改造套件","中","可验证核心技术，风险可控","单件市场更小，需适配多品牌","有精密机械能力"),
("自研制备整机","高","掌握产品与数据","市场小、回收期长","已有客户渠道或分离服务业务"),
])+'''<p><strong>建议：</strong>采购标杆机的同时，做“部件先行”。若公司本身有分离服务业务，可先用自研模块降低内部成本，再考虑对外销售。</p></section>
<section><h2>未来 30 天任务</h2><ol class="steps"><li>确定自研目的与投入上限。</li><li>列出 15 家访谈名单，优先 CRO 与 CDMO。</li><li>选定 5 个标准样品，同时用于采购测试和自研基线。</li><li>委托背压阀和气液分离两个主题的专利检索。</li><li>请 2 家泵厂提供 400 bar、200 mL/min 液态 CO2 泵头报价。</li></ol></section>''')

# ================= 来源 =================
lv={"A":"官方","B":"论文/专利","C":"报告/媒体"}
srows=[(f'<span id="s{i+1}">{i+1}</span>',f'<span class="tag {dict(A="g",B="b",C="y")[v[0]]}">{lv[v[0]]}</span>',f'<a href="{html.escape(v[2])}" rel="noopener">{v[1]}</a>',v[3]) for i,v in enumerate(SRC.values())]
page("sources.html","来源与局限","全部引用来源、可信度分级与数据缺口",
head("来源与局限",f"共 {len(SRC)} 条来源。官方规格与公告优先，市场报告和平台报价只作线索。")+
'''<section><h2>已知局限</h2><ul class="plain">
<li><strong>价格。</strong>公开成交价很少，多为预算或平台参考价。进口制备型没有找到国内成交价。</li>
<li><strong>参数。</strong>来自厂家页面，没有实测。多数页面通过自动提取阅读，关键数字在签约前应对照原文复核。</li>
<li><strong>市场规模。</strong>付费报告只读了公开摘要，其统计口径无法核实。</li>
<li><strong>论文。</strong>来自 PubMed 的条目主要依据摘要，未逐篇读全文。</li>
<li><strong>专利。</strong>状态取自公开页面的自动标注，不是法律结论。</li>
<li><strong>客户。</strong>名单来自公开披露，不代表这些企业当前有采购计划。</li></ul></section>
<section><h2>全部来源</h2>'''+table(["编号","类型","来源","用到的信息"],srows,"src",False)+'</section>')
print("ok")
