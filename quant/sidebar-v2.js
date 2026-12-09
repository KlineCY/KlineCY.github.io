/* Kline Quant: single navigation tree used across every quant section.
   Each top-level category is its own rounded, collapsible parent. */
(function () {
  "use strict";
  const host=document.getElementById("quantSidebar");
  if(!host)return;
  const page=host.dataset.page||"companies";
  const prefix=page==="companies"?"./":"../";
  const route=name=>prefix+(name==="companies"?"":name+"/");
  const home=page==="companies"?"../":"../../";
  const groups=[
    ["companies","量化公司"],
    ["assets","金融资产分类"],
    ["feeds","量化数据源"],
    ["research","策略研究与回测"],
    ["audit","研究设计与实证验证"],
    ["cpp","C++ 量化研究工具"],
    ["wiki","量化百科"],
    ["math","量化数学"],
    ["ml","机器学习"],
    ["papers","量化研究文献"],
    ["rankings","学术排名与资源"],
    ["news","全球宏观新闻"]
  ];
  const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const alpha=(a,b)=>String(a).localeCompare(String(b),"en",{sensitivity:"base"});
  const cnOrder={"中国":"China","美国":"United States","英国":"United Kingdom","法国":"France","荷兰":"Netherlands","德国":"Germany","加拿大":"Canada","瑞士":"Switzerland","中国香港":"Hong Kong","欧元区":"Euro Area","日本":"Japan","韩国":"South Korea","新加坡":"Singapore","印度":"India","国际机构":"International","巴西":"Brazil","澳大利亚":"Australia","新西兰":"New Zealand"};
  const sortGeo=(a,b)=>alpha(cnOrder[a]||a,cnOrder[b]||b);
  const subsection=(id,label,content,open=false)=>'<details class="q-nav-subgroup" id="'+id+'" '+(open?"open":"")+'><summary><span>'+label+'</span><span class="q-sub-chevron" aria-hidden="true">▸</span></summary><div class="q-nav-leaves" id="'+content+'"></div></details>';
  const staticMenu={
    companies:
      '<a class="q-menu-link" href="'+route("companies")+'institutional-quant-research.html">机构策略、容量与风险治理</a>'+
      '<a class="q-menu-link" href="'+route("companies")+'institutional-quant-economics.html">管理费、投资容量与机构经济模型</a>'+
      (page==="companies"
        ?'<button id="all" class="q-menu-link active" data-filter="all" type="button">全部公司 <span class="q-menu-count" id="allN"></span></button>'
        :'<a class="q-menu-link" href="'+route("companies")+'">全部公司</a>')+
      (page==="companies" ? 
        '<button type="button" class="q-sub-toggle" id="typeToggle" aria-expanded="false" aria-controls="typeSub"><span>按类型划分</span><span class="q-sub-chevron" aria-hidden="true">▸</span></button><div class="q-nav-leaves" id="typeSub" hidden></div>'+
        '<button type="button" class="q-sub-toggle" id="regionToggle" aria-expanded="false" aria-controls="regionSub"><span>按地区划分</span><span class="q-sub-chevron" aria-hidden="true">▸</span></button><div class="q-nav-leaves" id="regionSub" hidden></div>'
      :subsection("typeNavMenu","按类型划分","typeSub")+
       subsection("regionNavMenu","按地区划分","regionSub")),
    assets:
      '<a class="q-menu-link" href="'+route("assets")+'evidence-pricing.html">随机折现因子与资产定价检验</a>'+
      '<a class="q-menu-link" href="'+route("assets")+'evidence-stateprice.html">状态价格、复制与无套利价格区间</a>'+
      '<a class="q-menu-link" href="'+route("assets")+'">全部金融资产</a>'+
      '<a class="q-menu-link" href="'+route("assets")+'lab24-credit.html">信用迁移、损失分布与回收</a>'+
      '<a class="q-menu-link" href="'+route("assets")+'numerical-rates.html">固定收益期限结构、现金流与对冲</a>'+
      '<a class="q-menu-link" href="'+route("assets")+'numerical-options.html">期权PDE、自由边界与波动率曲面</a>'+
      '<a class="q-menu-link" href="'+route("assets")+'lab24-derivative.html">期权动态规划、复制与曲面条件</a>'+
      '<a class="q-menu-link" href="'+route("assets")+'lab24-rates.html">利率期限结构与现金流匹配</a>'+
      '<a class="q-menu-link" href="'+route("assets")+'atlas2026-credit.html">信用组合预期损失</a>'+
      '<a class="q-menu-link" href="'+route("assets")+'atlas2026-cashflows.html">现金流与贴现回收</a>'+
      '<a class="q-menu-link" href="'+route("assets")+'volatility-surface-greeks.html">期权Vanna、Volga与远期方差</a>'+
      '<a class="q-menu-link" href="'+route("assets")+'discount-curve-dv01-convexity.html">贴现曲线、DV01与凸性</a>'+
      '<a class="q-menu-link" href="'+route("assets")+'risk-and-pricing.html">资产定价、合同现金流与风险</a>'+
      '<a class="q-menu-link" href="'+route("assets")+'derivatives-pricing-lab.html">期权定价数值实验室</a>'+
      '<a class="q-menu-link" href="'+route("assets")+'credit-cashflow-models.html">债券、隔夜利率与信用现金流</a>'+
      subsection("marketNav","按市场 / 地区","marketChoices",page==="assets")+
      subsection("typeNav","按金融工具类型","typeChoices"),
    feeds:
      '<a class="q-menu-link" href="'+route("feeds")+'evidence-marketdesign.html">集合竞价、订单分配与市场事件模型</a>'+
      '<a class="q-menu-link" href="'+route("feeds")+'">全部数据字段</a>'+
      '<a class="q-menu-link" href="'+route("feeds")+'lab24-execution.html">执行路径、订单队列与市场冲击</a>'+
      '<a class="q-menu-link" href="'+route("feeds")+'numerical-market.html">高频金融与市场微观结构</a>'+
      '<a class="q-menu-link" href="'+route("feeds")+'execution-workflows.html">交易执行研究</a>'+
      '<a class="q-menu-link" href="'+route("feeds")+'atlas2026-execution.html">交易执行容量</a>'+
      '<a class="q-menu-link" href="'+route("feeds")+'point-in-time-vintage-diagnostics.html">历史数据版本与报价质量</a>'+
      '<a class="q-menu-link" href="'+route("feeds")+'orderbook-liquidity-structure.html">报价价差与订单流持续性</a>'+
      '<a class="q-menu-link" href="'+route("feeds")+'point-in-time-data.html">金融数据工程与历史可得信息</a>'+
      '<a class="q-menu-link" href="'+route("feeds")+'market-microstructure-lab.html">高频事件、成交量与订单簿</a>'+
      '<a class="q-menu-link" href="'+route("feeds")+'execution-microstructure-dynamics.html">队列成交与暂态价格冲击</a>'+
      '<a class="q-menu-link" href="'+route("feeds")+'?mode=providers">数据供应商目录</a>'+
      subsection("feedsCategoryNav","按数据类别","feedChoices",page==="feeds"),
    research:
      '<a class="q-menu-link" href="'+route("research")+'evidence-ledger.html">多资产交易会计与自融资约束</a>'+
      '<a class="q-menu-link" href="'+route("research")+'comprehensive-research.html">完整量化研究课程</a>'+
      '<a class="q-menu-link" href="'+route("research")+'system-research.html">系统化量化研究与实验</a>'+
      '<a class="q-menu-link" href="'+route("research")+'integrated-research.html">跨模型研究与完整应用</a>'+
      '<a class="q-menu-link" href="'+route("research")+'applied-systems.html">完整应用研究体系</a>'+
      '<a class="q-menu-link" href="'+route("research")+'multiscale-research.html">多尺度与实证量化研究</a>'+
      '<a class="q-menu-link" href="'+route("research")+'predictive-decision.html">金融预测学习与组合决策</a>'+
      '<a class="q-menu-link" href="'+route("research")+'structured-cashflow.html">抵押贷款证券与结构化现金流</a>'+
      '<a class="q-menu-link" href="'+route("research")+'distribution-funding.html">分布风险与跨市场定价</a>'+
      '<a class="q-menu-link" href="'+route("research")+'conditional-research.html">条件分布、资产定价与研究识别</a>'+
      '<a class="q-menu-link" href="'+route("research")+'process-research.html">随机过程、分布运输与稳健推断</a>'+
'<a class="q-menu-link" href="'+route("research")+'computational-research.html">数值计算与统计研究</a>'+
'<a class="q-menu-link" href="'+route("research")+'estimation-research.html">统计估计、数值稳定性与识别</a>'+
      '<a class="q-menu-link" href="'+route("research")+'finite-state-research.html">有限状态与动态研究</a>'+
      '<a class="q-menu-link" href="'+route("research")+'continuous-research.html">连续状态与数值金融研究</a>'+
      '<a class="q-menu-link" href="'+route("research")+'advanced-research.html">高级模型研究与数值实验</a>'+
      '<a class="q-menu-link" href="'+route("research")+'model-laboratories.html">完整模型与研究框架</a>'+
      '<a class="q-menu-link" href="'+route("research")+'depth-laboratories.html">量化深度研究专题</a>'+
      '<a class="q-menu-link" href="'+route("research")+'methods-laboratories.html">量化研究方法实验室</a>'+
      '<a class="q-menu-link" href="'+route("research")+'applied-laboratories.html">量化研究应用实验室</a>'+
      '<a class="q-menu-link" href="'+route("research")+'inference-laboratories.html">量化统计推断与预测证据</a>'+
      '<a class="q-menu-link" href="'+route("research")+'evidence-laboratories.html">量化研究证据实验室</a>'+
      '<a class="q-menu-link" href="'+route("research")+'">在线 Python 回测</a>'+
      '<a class="q-menu-link" href="'+route("research")+'lab24-portfolio.html">多资产约束、配置与风险分解</a>'+
      '<a class="q-menu-link" href="'+route("research")+'numerical-factors.html">实证资产定价与横截面研究</a>'+
      '<a class="q-menu-link" href="'+route("research")+'numerical-optim.html">约束组合优化与稳健配置</a>'+
      '<a class="q-menu-link" href="'+route("research")+'numerical-laboratories.html">高级量化数值研究实验室</a>'+
      '<a class="q-menu-link" href="'+route("research")+'portfolio-workflows.html">多资产组合研究</a>'+
      '<a class="q-menu-link" href="'+route("research")+'reproducible-workflows.html">可复现量化研究工作流</a>'+
      '<a class="q-menu-link" href="'+route("research")+'atlas2026-wealth.html">相对财富与波动拖累</a>'+
      '<a class="q-menu-link" href="'+route("research")+'atlas2026-signals.html">量化因子经济性</a>'+
      '<a class="q-menu-link" href="'+route("research")+'euler-risk-tail-attribution.html">Euler风险与尾部归因</a>'+
      '<a class="q-menu-link" href="'+route("research")+'?strategy=ma">策略超市 / Python 示例</a>'+
      '<a class="q-menu-link" href="'+route("research")+'execution-risk.html">衍生品、信用与真实执行专题</a>'+
      '<a class="q-menu-link" href="'+route("research")+'fund-portfolio-economics.html">基金资金、容量与风险平价</a>'+
      '<a class="q-menu-link" href="'+route("research")+'portfolio-path-and-margin.html">净值路径、杠杆与保证金</a>'+
      '<a class="q-menu-link" href="'+route("research")+'credit-derivatives-lab.html">信用衍生品与期货清算</a>'+
      subsection("researchStrategyNav","按策略选择","strategyChoices"),
    audit:
      '<a class="q-menu-link" href="'+route("audit")+'evidence-selection.html">多重检验、模型选择与回测过拟合</a>'+
      '<a class="q-menu-link" href="'+route("audit")+'evidence-causal.html">面板政策识别、局部设计与结构分解</a>'+
      '<a class="q-menu-link" href="'+route("audit")+'">完整研究验证课程</a>'+
      '<a class="q-menu-link" href="'+route("audit")+'lab24-data.html">时点一致性、样本划分与事件诊断</a>'+
      '<a class="q-menu-link" href="'+route("audit")+'numerical-inference.html">多元稳健推断与联合检验</a>'+
      '<a class="q-menu-link" href="'+route("audit")+'risk-workflows.html">风险模型研究</a>'+
      '<a class="q-menu-link" href="'+route("audit")+'lab24-panel.html">面板计量、配对样本与聚类误差</a>'+
      '<a class="q-menu-link" href="'+route("audit")+'doubly-robust-causal-analysis.html">IPW与双重稳健估计</a>'+
      '<a class="q-menu-link" href="'+route("audit")+'empirical-research-lab.html">实证验证、统计推断与资金审计</a>'+
      '<a class="q-menu-link" href="'+route("audit")+'causal-inference-estimators.html">断点、工具变量与合成对照</a>'+
      '<a class="q-menu-link" href="'+route("audit")+'#c01">历史数据与公司行为</a>'+
      '<a class="q-menu-link" href="'+route("audit")+'#c06">时序验证与Purging</a>'+
      '<a class="q-menu-link" href="'+route("audit")+'#c14">交易冲击与容量</a>'+
      '<a class="q-menu-link" href="'+route("audit")+'#c20">研究证据链</a>'+
      '<a class="q-menu-link" href="'+route("audit")+'audit_examples.cpp">C++17数值检验源码</a>',
    cpp:
      '<a class="q-menu-link" href="'+route("cpp")+'">研究工具库总览</a>'+
      '<a class="q-menu-link" href="'+route("cpp")+'#modules">C++ 源码与主题</a>'+
      '<a class="q-menu-link" href="'+route("cpp")+'advanced.html">数值算法与金融建模课程</a>'+
      '<a class="q-menu-link" href="'+route("cpp")+'fullstack.html">全链路数值与量化实证</a>'+
      '<a class="q-menu-link" href="'+route("cpp")+'extended.html">跨领域数学、机器学习与金融计算</a>'+
      '<a class="q-menu-link" href="'+route("cpp")+'research.html">数值分析、统计学习与真实交易研究</a>'+
      '<a class="q-menu-link" href="'+route("cpp")+'crossdomain.html">金融计量、Bayesian ML与市场过程</a>'+
      '<a class="q-menu-link" href="'+route("assets")+'credit-cashflow-models.html">债券、隔夜利率与信用现金流</a>'+
      '<a class="q-menu-link" href="'+route("feeds")+'execution-microstructure-dynamics.html">队列成交与暂态价格冲击</a>'+
      '<a class="q-menu-link" href="'+route("research")+'portfolio-path-and-margin.html">净值路径、杠杆与保证金</a>'+
      '<a class="q-menu-link" href="'+route("audit")+'causal-inference-estimators.html">断点、工具变量与合成对照</a>'+
      '<a class="q-menu-link" href="'+route("math")+'ohlc-realized-volatility.html">高低价波动率与隔夜跳空</a>'+
      '<a class="q-menu-link" href="'+route("math")+'lab24-state.html">随机状态模型、滤波与概率推断</a>'+
      '<a class="q-menu-link" href="'+route("math")+'numerical-simulation.html">随机模拟与方差缩减</a>'+
      '<a class="q-menu-link" href="'+route("math")+'timeseries-workflows.html">时间序列研究</a>'+
      '<a class="q-menu-link" href="'+route("math")+'lab24-network.html">金融网络、图扩散与风险结构</a>'+
      '<a class="q-menu-link" href="'+route("math")+'lab24-optim.html">约束优化、近端映射与权重求解</a>'+
      '<a class="q-menu-link" href="'+route("math")+'lab24-linear.html">矩阵分解、谱分析与多元数值计算</a>'+
      '<a class="q-menu-link" href="'+route("math")+'atlas2026-dependence.html">下行尾部相依</a>'+
      '<a class="q-menu-link" href="'+route("math")+'atlas2026-robust.html">稳健回归损失</a>'+
      '<a class="q-menu-link" href="'+route("math")+'atlas2026-tail.html">极端损失与尾部风险</a>'+
      '<a class="q-menu-link" href="'+route("math")+'asynchronous-financial-variation.html">异步高频收益与四次变差</a>'+
      '<a class="q-menu-link" href="'+route("ml")+'probabilistic-forecast-evaluation.html">分位、CRPS与概率评分</a>'+
      '<a class="q-menu-link" href="'+route("ml")+'lab24-learning.html">在线学习、概率预测与模型校准</a>'+
      '<a class="q-menu-link" href="'+route("ml")+'numerical-learning.html">机器学习数值求解与状态更新</a>'+
      '<a class="q-menu-link" href="'+route("ml")+'predictive-workflows.html">金融机器学习研究</a>'+
      '<a class="q-menu-link" href="'+route("ml")+'atlas2026-forecast.html">金融预测误差</a>'+
      '<a class="q-menu-link" href="'+route("ml")+'imbalanced-classification-evidence.html">分类评价与概率评分</a>'+
      '<a class="q-menu-link" href="'+route("cpp")+'#sitewide">全站互联C++17算法与课程</a>'+
      '<a class="q-menu-link" href="'+route("cpp")+'#massive">360节数理金融与真实交易专题</a>'+
      '<a class="q-menu-link" href="'+route("cpp")+'#workflow">实际数据与命令行</a>'+
      '<a class="q-menu-link" href="'+route("cpp")+'#assumptions">方法适用范围</a>',
    wiki:
      '<a class="q-menu-link" href="'+route("wiki")+'">全部词条</a>'+
      '<a class="q-menu-link" href="'+route("wiki")+'method-lexicon.html">数学与金融模型机制词典</a>'+
      '<a class="q-menu-link" href="'+route("math")+'inference-and-survival.html">统计推断与风险模型专题</a>'+
      '<a class="q-menu-link" href="'+route("math")+'ohlc-realized-volatility.html">高低价波动率与隔夜跳空</a>'+
      subsection("wikiCategoryNav","按知识主题","wikiCategories",page==="wiki")+
      subsection("wikiLearningNav","系统学习路径","wikiPaths"),
    math:
      '<a class="q-menu-link" href="'+route("math")+'">完整数学知识树</a>'+
      '<a class="q-menu-link" href="'+route("math")+'#math-reader-section">数学讲义正文</a>'+
      '<a class="q-menu-link" href="'+route("math")+'robust-statistics.html">稳健统计与时间序列数学</a>'+
      '<a class="q-menu-link" href="'+route("math")+'return-series-diagnostics.html">收益序列与概率信息</a>'+
      '<a class="q-menu-link" href="'+route("math")+'inference-and-survival.html">HAC与生存估计</a>'+
      subsection("mathDisciplineNav","按学科推进","mathDisciplineChoices",page==="math"),
    ml:
      '<a class="q-menu-link" href="'+route("ml")+'evidence-density.html">多元概率预测与分布校准</a>'+
      '<a class="q-menu-link" href="'+route("ml")+'evidence-shift.html">分布迁移、预测集合与选择性决策</a>'+
      '<a class="q-menu-link" href="'+route("ml")+'">完整机器学习课程树</a>'+
      '<a class="q-menu-link" href="'+route("ml")+'#atlas-reader-section">机器学习课程正文</a>'+
      '<a class="q-menu-link" href="'+route("ml")+'financial-ml-validation.html">金融机器学习与样本外验证</a>'+
      '<a class="q-menu-link" href="'+route("ml")+'predictive-risk-calibration.html">在线计数预测与概率可靠性</a>'+
      '<a class="q-menu-link" href="'+route("ml")+'probabilistic-forecast-evaluation.html">分位、CRPS与概率评分</a>'+
      subsection("mlDisciplineNav","按专题推进","mlDisciplineChoices",page==="ml"),
    papers:
      '<a class="q-menu-link" href="'+route("papers")+'">全部论文</a>'+
      '<a class="q-menu-link" href="'+route("papers")+'financial-ml-replication.html">论文复现、验证设计与统计证据</a>'+
      subsection("weekNav","按周浏览","weeks",page==="papers"),
    rankings:
      '<a class="q-menu-link" href="'+route("rankings")+'">全部学术网站</a>'+
      '<a class="q-menu-link" href="'+route("rankings")+'research-source-quality.html">研究资源、数据质量与证据评价</a>'+
      '<details class="q-nav-subgroup academic-fold" id="academicFold" '+(page==="rankings"?"open":"")+'><summary><span>按资源类别</span><span class="q-sub-chevron" aria-hidden="true">▸</span></summary><div class="q-nav-leaves academic-fold-items" id="catsNav"></div></details>',
    news:
      '<a class="q-menu-link" href="'+route("news")+'">全部新闻 / 官方发布源</a>'+
      '<a class="q-menu-link" href="'+route("news")+'atlas2026-macro.html">宏观实际收益与政策规则</a>'+
      '<a class="q-menu-link" href="'+route("news")+'macro-asset-transmission.html">宏观传导、利率与资金链条</a>'+
      subsection("regionNewsNav","按国家 / 地区","newsRegionChoices",page==="news")+
      subsection("topicNewsNav","按消息类型","newsTopicChoices")
  };
  host.innerHTML=
    '<a class="q-brand" href="'+route("companies")+'">Kline Quant</a>'+
    '<a class="q-home-link" href="'+route("research-links")+'">跨板块研究专题</a>'+
    '<a class="q-home-link" href="'+route("research")+'library.html">研究资料目录</a>'+
    '<nav class="q-nav-tree" aria-label="量化研究一级目录">'+
       groups.map(([id,label])=>
         '<details class="q-nav-group" data-group="'+id+'" '+(id===page?"open":"")+'>'+
           '<summary><a class="q-nav-title'+(id===page?" is-active":"")+'" href="'+route(id)+'"'+(id===page?' aria-current="page"':'')+'>'+label+'</a>'+
            '<span class="q-chevron" aria-hidden="true">▸</span></summary>'+
           '<div class="q-nav-items">'+staticMenu[id]+'</div>'+
         '</details>').join("")+
    '</nav>'+
    '<a href="'+home+'" class="q-home-link">个人主页</a>';
  for (const menu of host.querySelectorAll(".q-nav-group > .q-nav-items")) {
    const links = Array.from(menu.children).filter(el => el.matches("a.q-menu-link"));
    if (links.length <= 6) continue;
    const group = document.createElement("details");
    group.className = "q-nav-subgroup";
    const summary = document.createElement("summary");
    summary.textContent = "专题与资料";
    const list = document.createElement("div");
    list.className = "q-nav-leaves";
    group.append(summary, list);
    menu.append(group);
    list.append(...links.slice(4));
    group.open = links.slice(4).some(a => new URL(a.href).pathname === location.pathname);
  }
  if (!document.getElementById("course-site-nav-toggle")) {
    const button = document.createElement("button");
    button.className = "q-site-menu-toggle";
    button.type = "button";
    button.textContent = "展开站点导航";
    button.setAttribute("aria-controls", host.id);
    button.setAttribute("aria-expanded", "false");
    host.before(button);
    host.classList.add("q-site-menu-collapsible");
    const setExpanded = open => {
      button.setAttribute("aria-expanded", String(open));
      button.textContent = open ? "收起站点导航" : "展开站点导航";
      host.classList.toggle("q-site-menu-expanded", open);
    };
    button.addEventListener("click", () => setExpanded(button.getAttribute("aria-expanded") === "false"));
    host.addEventListener("keydown", event => {
      if (event.key === "Escape" && window.matchMedia("(max-width:820px)").matches &&
          host.classList.contains("q-site-menu-expanded")) {
        setExpanded(false);
        button.focus();
        event.preventDefault();
      }
    });
    window.matchMedia("(max-width:820px)").addEventListener("change", event => {
      if (!event.matches) setExpanded(false);
    });
  }
  // A summary opens/closes its own subtree; clicking the title navigates.
  host.querySelectorAll(".q-nav-group > summary > a").forEach(a=>{
    a.addEventListener("click",e=>e.stopPropagation());
  });
  // Keep navigation within the current document. Reloading the same page for
  // a category was causing a visible flash and a scroll position reset.
  const cleanPath=p=>p.replace(/\/index\.html$/,"/").replace(/\/+$/,"/");
  host.addEventListener("click",event=>{
    const a=event.target.closest("a[href]");
    if(!a||!host.contains(a))return;
    const dest=new URL(a.href,location.href);
    if(dest.origin!==location.origin || cleanPath(dest.pathname)!==cleanPath(location.pathname))return;
    const params=dest.searchParams;
    if(a.classList.contains("q-nav-title")){
      event.preventDefault();
      const group=a.closest(".q-nav-group");
      if(group)group.open=!group.open;
      return;
    }
    let handled=false;
    if(page==="companies"&&typeof window.apply==="function"){
      const type=params.get("kind"),value=params.get("value");
      if((type==="type"||type==="region")&&value){
        window.apply(type,value);
        const toggle=document.getElementById(type+"Toggle");
        if(toggle&&toggle.getAttribute("aria-expanded")!=="true")toggle.click();
        handled=true;
      }else if(!dest.search){window.apply("all","");handled=true;}
    }
    if(page==="assets"&&typeof window.selectView==="function"){
      const v=params.get("view")==="type"?"type":"market",focus=params.get("focus")||"";
      window.selectView(v,focus,false);
      handled=true;
    }
    if(page==="papers"&&typeof window.setIssue==="function"){
      window.setIssue(params.get("issue")||"");handled=true;
    }
    if(page==="rankings"){
      const category=document.getElementById("cat");
      if(category){category.value=params.get("category")||"";category.dispatchEvent(new Event("change",{bubbles:true}));handled=true;}
    }
    if(page==="news"){
      const region=document.getElementById("region"),topic=document.getElementById("category");
      if(region&&topic){
        region.value=params.get("region")||"";
        topic.value=params.get("category")||"";
        topic.dispatchEvent(new Event("change",{bubbles:true}));
        handled=true;
      }
    }
    if(page==="research"&&typeof window.selectStrategy==="function"){
      const id=params.get("strategy");
      if(id)window.selectStrategy(id);
      handled=true;
    }
    if(page==="ml"&&typeof window.mlSelectDiscipline==="function"){
      window.mlSelectDiscipline(params.get("discipline")||"");
      const coverage=document.getElementById("coverageFilter");
      if(coverage){
        coverage.value=params.get("status")==="complete"?"complete":"";
        coverage.dispatchEvent(new Event("change",{bubbles:true}));
      }
      handled=true;
    }
    if(page==="math"&&typeof window.mathSelectDiscipline==="function"){
      const discipline=params.get("discipline")||"";
      window.mathSelectDiscipline(discipline);
      const coverage=document.getElementById("coverageFilter");
      if(coverage&&params.has("status")){
        coverage.value=params.get("status");
        coverage.dispatchEvent(new Event("change",{bubbles:true}));
      }
      handled=true;
    }
    if(page==="wiki"&&typeof window.wikiSetCategory==="function"&&typeof window.wikiSetPath==="function"){
      const c=params.get("category"),p=params.get("path");
      if(p)window.wikiSetPath(p);
      else window.wikiSetCategory(c||"");
      handled=true;
    }
    if(page==="feeds"){
      const mode=params.get("mode");
      if(mode==="providers"){
        document.getElementById("modeProviders")?.click();
        handled=true;
      }else{
        document.getElementById("modeFields")?.click();
        const category=document.getElementById("category");
        if(category){
          category.value=params.get("category")||"";
          category.dispatchEvent(new Event("change",{bubbles:true}));
          handled=true;
        }
      }
    }
    if(handled){
      event.preventDefault();
      history.replaceState(null,"",dest.pathname+dest.search+dest.hash);
    }
  },true);
  // Prevent a scrollbar reanchor inside the independent sidebar when a tree
  // node expands or contracts. The document itself must not move.
  let lastNavTop=null;
  host.addEventListener("pointerdown",event=>{
    if(window.innerWidth<=820)return;
    if(event.target.closest(".q-nav-group > summary,.q-nav-subgroup > summary,.q-sub-toggle"))
      lastNavTop=host.scrollTop;
  },true);
  host.addEventListener("toggle",()=>{
    if(lastNavTop===null||window.innerWidth<=820)return;
    const top=lastNavTop;
    lastNavTop=null;
    requestAnimationFrame(()=>{host.scrollTop=top});
  },true);

  // For an inactive module, turn its data-backed subcategories into true links.
  function fill(id,values,onClick){
    const target=document.getElementById(id);if(!target)return;
    for(const row of values){
      const link=document.createElement("a");
      link.className="q-menu-link q-subitem";
      link.href=onClick(row);
      link.textContent=row.label||row.name||row;
      target.appendChild(link);
    }
  }
  function getJson(url){return fetch(url).then(r=>{if(!r.ok)throw Error("HTTP "+r.status);return r.json()}).catch(()=>null)}
  if(page!=="companies"){
    getJson(route("companies")+"companies.json").then(d=>{
      if(!d?.companies)return;
      const rows=d.companies;
      const labels={"主观基金":"Discretionary","做市商":"Market Maker","对冲基金":"Hedge Fund","综合资管":"Multi-Asset","自营交易":"Proprietary Trading","量化资管":"Quant Manager"};
      const count=(kind,value)=>rows.filter(x=>x[kind]===value).length;
      fill("typeSub",[...new Set(rows.map(x=>x.category))].sort((a,b)=>alpha(labels[a]||a,labels[b]||b)).map(v=>({name:v,label:v+" ("+count("category",v)+")"})),r=>route("companies")+"?kind=type&value="+encodeURIComponent(r.name));
      fill("regionSub",[...new Set(rows.map(x=>x.country))].sort(sortGeo).map(v=>({name:v,label:v+" ("+count("country",v)+")"})),r=>route("companies")+"?kind=region&value="+encodeURIComponent(r.name));
    });
  }
  if(page!=="assets"){
    getJson(route("assets")+"data.json").then(d=>{
      if(!d?.assets)return;
      const arr=d.assets;
      const names=(key)=>[...new Set(arr.map(x=>x[key]))].sort((a,b)=>alpha(cnOrder[a]||a,cnOrder[b]||b));
      fill("marketChoices",names("market").map(n=>({name:n,label:n+" ("+arr.filter(x=>x.market===n).length+")"})),r=>route("assets")+"?view=market&focus="+encodeURIComponent(r.name));
      fill("typeChoices",names("instrument_group").map(n=>({name:n,label:n+" ("+arr.filter(x=>x.instrument_group===n).length+")"})),r=>route("assets")+"?view=type&focus="+encodeURIComponent(r.name));
    });
  }
  // Every module can browse the core data feed taxonomy without losing its parent tree.
  getJson(route("feeds")+"catalog.json").then(d=>{
    if(!d?.categories)return;
    fill("feedChoices",d.categories.map(c=>({name:c.id,label:c.title+" ("+c.subgroups.reduce((n,g)=>n+g.item_ids.length,0)+")"})),r=>route("feeds")+"?category="+encodeURIComponent(r.name));
  });
  getJson(route("research")+"strategies.json").then(d=>{
    if(!d?.strategies)return;
    fill("strategyChoices",[...d.strategies].sort((a,b)=>alpha(a.name,b.name)).map(t=>({name:t.id,label:t.name})),r=>route("research")+"?strategy="+encodeURIComponent(r.name));
  });
  getJson(route("wiki")+"manifest.json").then(d=>{
    if(!d?.categories)return;
    fill("wikiCategories",[...d.categories].sort((a,b)=>alpha(a.english,b.english)).map(c=>({name:c.id,label:c.name+" ("+c.count+")"})),r=>route("wiki")+"?category="+encodeURIComponent(r.name));
    fill("wikiPaths",d.learning_paths.map(p=>({name:p.id,label:p.title})),r=>route("wiki")+"?path="+encodeURIComponent(r.name));
  });
  getJson(route("math")+"curriculum.json").then(d=>{
    if(!d?.disciplines)return;
    fill("mathDisciplineChoices",d.disciplines.map(x=>({name:x.id,label:x.title})),r=>route("math")+"?discipline="+encodeURIComponent(r.name));
  });
  getJson(route("ml")+"atlas-topics.json").then(d=>{
    if(!d?.topics)return;
    fill("mlDisciplineChoices",d.topics.map(x=>({name:x.id,label:x.title+" ("+x.count+")"})),r=>route("ml")+"?discipline="+encodeURIComponent(r.name));
  });
  if(page!=="papers"){
    getJson(route("papers")+"data.json").then(d=>{
      if(!d?.issues)return;
      fill("weeks",[...d.issues].sort((a,b)=>b.date.localeCompare(a.date)).map(w=>({name:w.date,label:w.date+" ("+w.papers.length+")"})),r=>route("papers")+"?issue="+encodeURIComponent(r.name));
    });
  }
  if(page!=="rankings"){
    getJson(route("rankings")+"sites.json").then(d=>{
      if(!d?.sites)return;
      const cats=[...new Set(d.sites.flatMap(s=>s.categories))].sort(alpha);
      fill("catsNav",cats.map(x=>({name:x,label:x})),r=>route("rankings")+"?category="+encodeURIComponent(r.name));
    });
  }
  // News uses links rather than global mutable callbacks, so each option works from any page.
  getJson(route("news")+"sources.json").then(d=>{
    if(!d?.regions)return;
    fill("newsRegionChoices",[...d.regions].sort((a,b)=>sortGeo(a.name,b.name)).map(r=>({name:r.name,label:r.name})),r=>route("news")+"?region="+encodeURIComponent(r.name));
    fill("newsTopicChoices",["央行","财政","宏观数据"].map(name=>({name,label:name})),r=>route("news")+"?category="+encodeURIComponent(r.name));
  });
})();

(function(){
 const key=location.pathname.split('/').pop().replace(/\.html$/,'');
 if(!new Set(["conditional-poisson-binomial","conditional-weighted-bernoulli","conditional-compound-poisson","conditional-convolution-cdf","conditional-conditional-bernoulli","conditional-exponential-tilt","conditional-entropy-kl","conditional-js-divergence","conditional-mutual-information","conditional-conditional-mi","conditional-coarse-kl","conditional-markov-entropy-rate","conditional-beta-predictive","conditional-gamma-poisson-predictive","conditional-normal-predictive","conditional-dirichlet-predictive","conditional-beta-model-evidence","conditional-prequential-beta","conditional-dft-parseval","conditional-cross-phase","conditional-welch-coherence","conditional-fir-response","conditional-ar1-spectrum","conditional-one-sided-bands","conditional-call-strip-atoms","conditional-digital-secant-bounds","conditional-call-power-moment","conditional-convex-payoff-replication","conditional-put-call-parity-fit","conditional-call-quantile-es","conditional-float-weights","conditional-divisor-continuity","conditional-price-total-return","conditional-capped-proportional-weights","conditional-rebalance-drift","conditional-tracking-residual","conditional-roll-spread","conditional-amihud-aggregation","conditional-time-weighted-spread","conditional-spread-impact-decomposition","conditional-signed-flow-slope","conditional-depth-elasticity","conditional-bounded-missing-mean","conditional-randomized-ate-bounds","conditional-lee-fractional-trim","conditional-binary-benefit-bounds","conditional-pattern-mixture-shift","conditional-minimax-regret-interval","conditional-experiment-unit-exposure-equivalence","conditional-experiment-rare-count-approximation","conditional-experiment-tilted-bernoulli-factor","conditional-experiment-js-mi-equivalence","conditional-experiment-conditional-information-chain","conditional-experiment-markov-information-flow","conditional-experiment-beta-plugin-variance","conditional-experiment-gamma-plugin-variance","conditional-experiment-prequential-model-factor","conditional-experiment-fir-parseval-chain","conditional-experiment-phase-shift-energy","conditional-experiment-coherence-scale-invariance","conditional-experiment-digital-atom-recovery","conditional-experiment-implied-variance-repricing","conditional-experiment-parity-payoff-chain","conditional-experiment-float-cap-active-share","conditional-experiment-index-event-return","conditional-experiment-rebalance-cost-covariance","conditional-experiment-book-trade-cost","conditional-experiment-roll-direction-model","conditional-experiment-liquidity-unit-scaling","conditional-experiment-ate-regret-chain","conditional-experiment-missing-sensitivity-nesting","conditional-experiment-lee-affine-equivariance"]).has(key))return;
 function mount(){const main=document.querySelector('main');if(!main)return;const s=document.createElement('section'),h=document.createElement('h2'),p=document.createElement('p'),a=document.createElement('a'),b=document.createElement('a');h.textContent='完整数值结果';a.href=key+'-results.csv';a.download='';a.textContent='下载全部结果CSV';b.href='conditional-results.html?study='+encodeURIComponent(key);b.textContent='查看输入及输出表';p.append(a,document.createTextNode('　'),b);s.append(h,p);main.append(s);}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',mount,{once:true});else mount();
})();
