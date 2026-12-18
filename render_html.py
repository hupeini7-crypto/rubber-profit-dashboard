# -*- coding: utf-8 -*-
"""渲染增强版 HTML：保留季节性图，新增核心指标历史走势、上游原料分流分析、下游轮胎生产传导分析。
依赖同目录 echarts.min.js（本地引用，离线可用）。"""
import json
from pathlib import Path

with open(Path(__file__).resolve().parent / 'site_data.json', encoding='utf-8') as f:
    P = json.load(f)

DATA_JSON = json.dumps(P, ensure_ascii=False)

HTML = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>天然橡胶产业链利润分析</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family:"Microsoft YaHei",Arial,sans-serif; background:#eef1f5; color:#1f2937; }
  header { background:linear-gradient(135deg,#0f4c81,#1f7a8c); color:#fff; padding:22px 30px; }
  header h1 { margin:0; font-size:23px; font-weight:700; }
  header p { margin:6px 0 0; opacity:.88; font-size:12.5px; }
  .view-switch { display:flex; flex-wrap:wrap; gap:8px; margin-top:14px; }
  .view-switch button { padding:6px 14px; border:1px solid #c7e2ef; border-radius:7px; color:#fff; background:transparent; cursor:pointer; font:inherit; font-size:13px; }
  .view-switch button[aria-pressed="true"] { color:#0f4c81; background:#fff; font-weight:700; }
  .wrap { margin:20px 28px; }
  .sec { background:#fff; border-radius:12px; box-shadow:0 2px 10px rgba(0,0,0,.05); padding:18px 20px; margin-bottom:22px; }
  .sec h2 { font-size:18px; border-left:5px solid #1f7a8c; padding-left:11px; margin:0 0 14px; color:#0f4c81; }
  .note { font-size:12px; color:#64748b; line-height:1.7; background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:10px 12px; }
  .disclaim { font-size:11.5px; color:#94a3b8; }
  .review-nav { display:flex; flex-wrap:wrap; gap:6px 16px; margin-bottom:14px; font-size:13px; }
  .review-nav a, .watch-card a, .review-table a { color:#0f4c81; }
  .cards { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr)); gap:14px; }
  .watch-card { border:1px solid #dbe7ef; border-radius:10px; padding:12px; background:#f8fafc; font-size:13px; line-height:1.6; }
  .watch-card h3 { margin:4px 0 6px; font-size:15px; }
  .watch-card p { margin:5px 0; }
  .watch-card.improving { border-color:#f2b7b5; background:#fff6f5; --watch-change:#a61b1b; }
  .watch-card.worsening { border-color:#b9dfc3; background:#f2faf4; --watch-change:#166534; }
  .watch-status, .watch-change { color:var(--watch-change, #475569); font-weight:700; }
  .review-label { font-size:12px; color:#475569; }
  .review-title { margin:18px 0 8px; font-size:15px; color:#0f4c81; }
  .review-table { overflow-x:auto; }
  .review-table table { margin:0; }
  .review-detail { margin:12px 0; font-size:13px; }
  .review-detail summary { cursor:pointer; color:#0f4c81; font-weight:600; margin-bottom:8px; }
  .spot-summary { margin:0 0 12px; }
  .spot-tables { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr)); gap:16px; }
  .spot-tables > div { min-width:0; }
  .spot-table th[scope="row"] { background:#fff; font-weight:500; }
  .spot-table .spot-num { text-align:right; white-space:nowrap; font-variant-numeric:tabular-nums; }
  .spot-positive { color:#a61b1b; font-weight:600; }
  .spot-changes { display:grid; grid-template-columns:auto auto; gap:2px 8px; margin-top:4px; font-size:11px; line-height:1.35; text-align:right; white-space:nowrap; }
  .spot-changes dt { text-align:left; color:#475569; }
  .spot-changes dd { margin:0; }
  .spot-summary .spot-changes { display:inline-grid; vertical-align:middle; margin:0 6px; }
  .spot-negative { color:#166534; font-weight:600; }
  .spot-months { display:flex; flex-wrap:wrap; gap:8px; margin:8px 0 14px; padding:0; list-style:none; }
  .spot-months li { background:#f1f5f9; border-radius:6px; padding:5px 9px; font-size:12px; }
  .spot-curve { width:100%; height:410px; min-width:0; }
  @media(max-width:600px){ .spot-curve { height:360px; } }
  .spot-history { margin:12px 0 18px; padding:10px 12px; border:1px solid #dbe7ef; border-radius:9px; }
  .spot-history label { display:flex; flex-wrap:wrap; align-items:center; gap:5px 9px; color:#0f4c81; font-size:13px; font-weight:600; }
  .spot-history select { width:auto; max-width:100%; min-width:0; }
  .spot-history-canvas { width:100%; height:315px; min-width:0; }
  .spot-history-readout { display:flex; flex-wrap:wrap; gap:4px 14px; margin:8px 0 0; color:#475569; font-size:12px; line-height:1.6; }
  .spot-trend-link { padding:0; border:0; background:none; color:#0f4c81; text-align:left; text-decoration:underline; font:inherit; cursor:pointer; }
  .mov { display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-top:8px; }
  .movbox { background:#f8fafc; border:1px solid #e2e8f0; border-radius:9px; padding:10px 12px; }
  .movbox h4 { margin:0 0 6px; font-size:13px; }
  .movbox .up { color:#0e7c66; } .movbox .down { color:#a83232; }
  .drivers { margin-top:12px; }
  .drivers table { width:100%; border-collapse:collapse; font-size:12px; }
  .drivers th,.drivers td { border:1px solid #e2e8f0; padding:6px 8px; text-align:left; vertical-align:top; }
  .drivers th { background:#f1f5f9; }
  .tag { display:inline-block; font-size:10.5px; padding:1px 7px; border-radius:10px; margin-left:6px; vertical-align:middle; }
  .tag.fact { background:#dcfce7; color:#166534; } .tag.guess { background:#fef9c3; color:#854d0e; }
  .tag.formula { background:#ede9fe; color:#5b21b6; } .tag.struct { background:#e0f2fe; color:#075985; }
  .tag.nr { background:#ffe4e6; color:#9f1239; }
  .divflag { font-size:12px; font-weight:600; }
  .divflag.gap { color:#b45309; background:#fef3c7; border-radius:6px; padding:1px 6px; }
  .tag.warn { background:#fee2e2; color:#991b1b; }
  .seg { margin-bottom:10px; }
  .grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(440px,1fr)); gap:16px; }
  .card { background:#fff; border:1px solid #e7edf3; border-radius:10px; padding:12px 14px 6px; }
  .card h3 { margin:0 0 2px; font-size:14px; font-weight:600; color:#334155; }
  .badge { font-size:10.5px; padding:1px 8px; border-radius:9px; margin-left:6px; }
  .b-profit{background:#fee2e2;color:#991b1b;} .b-income{background:#dcfce7;color:#166534;}
  .b-price{background:#e0f2fe;color:#075985;} .b-spread{background:#fef3c7;color:#92400e;} .b-fx{background:#ede9fe;color:#5b21b6;}
  .b-operate{background:#fce7f3;color:#9d174d;}
  .core-star{color:#f59e0b; margin-left:4px;}
  .stat { width:100%; border-collapse:collapse; margin:8px 0 4px; font-size:12px; }
  .stat td { padding:4px 6px; border-bottom:1px solid #f1f5f9; }
  .stat td:first-child { color:#64748b; width:42%; }
  .up { color:#0e7c66; font-weight:600; } .down { color:#a83232; font-weight:600; } .neutral{color:#475569;}
  .anom { color:#a83232; font-weight:600; }
  .analysis { font-size:12px; color:#334155; line-height:1.65; margin:4px 0; background:#f8fafc; border-radius:6px; padding:7px 9px; }
  .caliber { font-size:11px; color:#94a3b8; line-height:1.6; margin-top:2px; }
  .dq { font-size:11px; color:#991b1b; background:#fee2e2; border-radius:6px; padding:5px 8px; margin-top:4px; }
  .chart { width:100%; height:300px; margin-top:4px; }
  .hist-chart { width:100%; height:230px; margin-top:6px; }
  .hist-cap { font-size:11px; color:#475569; background:#f1f5f9; border-radius:6px; padding:4px 8px; margin-top:4px; }
  .seas-cap { font-size:11px; color:#0f4c81; background:#f1f5f9; border-radius:6px; padding:5px 8px; margin-top:4px; }
  .controls { display:flex; flex-wrap:wrap; gap:12px; align-items:center; margin-bottom:12px; }
  .controls label { font-size:13px; }
  select, .btn { font-size:13px; padding:5px 9px; border-radius:7px; border:1px solid #cbd5e1; background:#fff; }
  .btn { cursor:pointer; background:#1f7a8c; color:#fff; border:none; }
  .btn.active { background:#0f4c81; }
  .lk-grid { display:grid; grid-template-columns:1.4fr 1fr; gap:16px; }
  @media(max-width:900px){ .lk-grid{grid-template-columns:1fr;} .mov{grid-template-columns:1fr;} }
  .lk-chart { width:100%; height:340px; }
  .corr-box { background:#f8fafc; border:1px solid #e2e8f0; border-radius:9px; padding:12px 14px; font-size:13px; line-height:1.8; }
  .corr-box b { color:#0f4c81; }
  .concl { font-size:12px; color:#334155; background:#fff7ed; border:1px solid #fed7aa; border-radius:8px; padding:8px 10px; margin-top:8px; line-height:1.7; }
</style>
</head>
<body>
<header>
  <h1>天然橡胶产业链利润分析</h1>
  <p id="hd-sub"></p>
  <nav class="view-switch" aria-label="查看版面">
    <button id="profit-view-button" type="button" aria-controls="profit-dashboard" aria-pressed="true">利润分析</button>
    <button id="spot-view-button" type="button" aria-controls="spot-valuation" aria-pressed="false">现货估值</button>
  </nav>
</header>
<div class="wrap">
  <main id="profit-dashboard">
  <!-- 一、产业链利润观察 -->
  <div class="sec">
    <h2>本期利润追踪</h2>
    <nav class="review-nav" aria-label="分析导航">
      <a href="#driver-review">利润变化对照</a><a href="#upstream-spread">上游价差</a>
      <a href="#downstream-op">轮胎经营</a><a href="#nr-divergence">NR 背离</a><a href="#ind-sec">全部指标</a>
    </nav>
    <div class="cards" id="watch-cards"></div>
    <p class="note" id="nr-watch" hidden></p>
    <details class="review-detail" id="driver-review">
      <summary>查看售价、成本与汇率对照</summary>
      <p class="review-label">每行使用利润与对照指标共有的起止日期。因指标更新节奏不同，每行日期可能不同。表中列出同期变化，利润贡献需以已核实的公式和系数另算。</p>
      <div class="drivers review-table" tabindex="0" aria-label="利润与对照指标同期变化">
        <table id="driver-tbl"><thead><tr><th>利润／收益</th><th>共同窗口</th><th>利润／收益变化</th><th>售价、成本或汇率变化</th></tr></thead><tbody></tbody></table>
      </div>
    </details>
    <div id="upstream-spread"></div>
    <div id="downstream-op"></div>
  </div>

  <!-- 二、指标分析 + 季节性图 -->
  <div class="sec" id="ind-sec">
    <h2>指标分析（分类 · 最新值 · 分位 · 历史走势 · 季节性）</h2>
    <div class="note" id="ind-note"></div>
    <div id="segments"></div>
  </div>

  <!-- 三、盘面 vs 产业背离扫描 -->
  <div class="sec" id="nr-divergence">
    <h2>NR 盘面与产业背离</h2>
    <div class="note" id="div-note"></div>
    <div class="drivers" id="div-scan"></div>
  </div>

  <!-- 四、联动分析 -->
  <div class="sec">
    <h2>产业链联动分析（结构响应 · 盘面联动）</h2>
    <div class="note">联动基于现有数据；频率切换为日度向下聚合（周=当周有效观测均值，月=当月有效观测均值），按共同时间窗对齐，并展示匹配覆盖率、有效样本量 n、统计周期与数据截至日，绝不将低频数据伪造为日度。涉及<b>周度经营指标</b>（产能利用率/产量/库存天数）的对，默认<b>按周对齐</b>。<b>切换"对比方式（水平值/差分/涨跌幅）"或频率时，相关系数 r、有效样本量 n、覆盖率、领先滞后与自动结论均会同步重新计算（在 Python 端按所选模式与频率真实重算，非沿用）。</b>支持<b>自定义滞后</b>：对当前联动对选择"Y 滞后 k 期"（k=0 为同步），r 与 n 在 Python 端按该模式×频率真实重算（日度 0–20 期、周度 0–8 期、月度 0–6 期；滞后 1 期=该频率下一个样本间隔）。<b>相关矩阵</b>给出核心 10 指标 + NR 收盘价的<b>一阶差分相关</b>（避免水平趋势伪相关），全员统一聚合到周频，或仅日度指标的日频版本；|r|≥0.5 深色显著、0.3–0.5 中等、&lt;0.3 弱。相关性/领先滞后仅基于真实匹配样本。<b>结构响应型</b>可解读产业内部传导规律（利润→开工→产量→库存等）；<b>盘面联动型</b>研究产业指标（收益/利润/价差/开工/产量/库存）与 NR 盘面价格的关系，相关性≠因果、不构成价格预测。<span class="tag struct">结构响应</span><span class="tag nr">盘面联动</span></div>
    <div class="controls">
      <label>频率：</label>
      <button class="btn active" data-f="daily" onclick="setFreq('daily')">日度</button>
      <button class="btn" data-f="weekly" onclick="setFreq('weekly')">周度</button>
      <button class="btn" data-f="monthly" onclick="setFreq('monthly')">月度</button>
      <label>对比方式：</label>
      <button class="btn active" data-m="level" onclick="setMode('level')">水平值</button>
      <button class="btn" data-m="diff" onclick="setMode('diff')">差分(变化额)</button>
      <button class="btn" data-m="return" onclick="setMode('return')">涨跌幅(%)</button>
      <label>联动对：</label>
      <select id="pair-sel" onchange="onPairChange()"></select>
      <label>自定义滞后（Y 滞后）：</label>
      <select id="lag-sel" onchange="drawLink()"></select>
    </div>
    <div class="lk-grid">
      <div><div class="lk-chart" id="lk-line"></div></div>
      <div>
        <div class="corr-box" id="lk-corr"></div>
        <div class="lk-chart" id="lk-lag" style="height:260px;"></div>
      </div>
    </div>
    <h3 style="margin:22px 0 8px;color:#0f4c81;font-size:15px;">跨指标相关矩阵（核心 10 + NR收盘价，一阶差分相关）</h3>
    <div class="controls" id="cm-controls" style="margin-bottom:8px;">
      <label>矩阵版本：</label>
      <button class="btn active" data-cm="weekly" onclick="setCorrMode('weekly')">周频（全员 11 项，统一聚合）</button>
      <button class="btn" data-cm="daily" onclick="setCorrMode('daily')">日频（仅日度指标）</button>
    </div>
    <div class="note" id="cm-note"></div>
    <div id="corr-heatmap" style="height:560px;"></div>
  </div>

  <div class="sec">
    <h2>数据口径与使用边界</h2>
    <div class="note" id="foot-note"></div>
  </div>

  </main>
  <section class="sec" id="spot-valuation" aria-labelledby="spot-valuation-title" hidden>
    <h2 id="spot-valuation-title">泰混现货估值</h2>
    <div id="spot-valuation-body"></div>
  </section>
</div>
<script src="echarts.min.js"></script>
<script>
const P = __DATA__;
const MONTHS = ['1月','2月','3月','4月','5月','6月','7月','8月','9月','10月','11月','12月'];
const CATNAME = {profit:'理论利润',income:'实际收益',price:'价格',spread:'价差',fx:'汇率',operate:'经营指标'};

document.getElementById('hd-sub').textContent =
  '日度截至 '+P.meta.asof_daily+' ｜ 周度经营截至 '+P.meta.asof_weekly+' ｜ 生成于 '+P.meta.generated+' ｜ '+(P.summary.refresh.success?'Excel 外链已刷新':'使用源表已保存数据（外链未在本机刷新）');

function countInd(){let n=0;for(const k in P.segments)n+=P.segments[k].indicators.length;return n;}

/* ---------- 摘要 ---------- */
function fmt(v){ return v==null ? '—' : v; }
function signed(v){ return v==null ? '—' : (v>0 ? '+' : '')+v; }
function indicatorId(sheet, name){ return 'indicator-'+sheet+'-'+name; }
function indicatorLink(sheet, name, label=name){
  return '<a href="#'+encodeURIComponent(indicatorId(sheet,name))+'">'+label+'</a>';
}

function profitStatus(d){
  if(d.cat==='profit'){
    if(d.prev<0 && d.latest>0) return '由亏转盈';
    if(d.prev>0 && d.latest<0) return '由盈转亏';
    if(d.latest===0) return '达到盈亏平衡';
    if(d.prev!=null && d.latest<0 && d.chg20) return d.chg20>0 ? '亏损收窄' : '亏损扩大';
    if(d.latest<0) return '仍在亏损';
  }
  const label=d.cat==='income' ? '收益' : '利润';
  if(d.chg20==null) return '近期变化样本不足';
  return label+(d.chg20===0?'持平':d.chg20>0?'回升':'下降');
}

function renderSummary(){
  const s=P.summary;
  const select=(sheet)=>s.core.filter(d=>d.sheet===sheet && ['profit','income'].includes(d.cat))
    .sort((a,b)=>watchScore(b)-watchScore(a))[0];
  const watchScore=d=>Math.max(Math.abs(d.hist_q-50), 2*Math.abs(d.chg20_q ?? 0));
  const items=[select('上游'),select('中游'),...s.core.filter(d=>d.sheet==='下游' && d.cat==='profit')].filter(Boolean);
  document.getElementById('watch-cards').innerHTML=items.map(d=>{
    const trend=d.chg20>0 ? ' improving' : d.chg20<0 ? ' worsening' : '';
    const tire=d.name.startsWith('全钢') ? '全钢' : '半钢';
    const check=d.sheet==='下游'
      ? '<a href="#downstream-op">核对'+tire+'开工、产量与库存</a>'
      : d.sheet==='上游' ? '<a href="#upstream-spread">核对原料价格与价差</a>'
      : '<a href="#driver-review" data-expand-driver>核对海外报价、汇率与盘面</a>';
    return '<article class="watch-card'+trend+'"><span class="review-label">'+d.sheet+' · '+CATNAME[d.cat]+
      (d.unconfirmed?' · 口径待确认':'')+'</span><h3>'+indicatorLink(d.sheet,d.name)+
      ' · <span class="watch-status">'+profitStatus(d)+'</span></h3>'+
      '<p><strong>'+d.latest+' '+d.unit+'</strong> ｜ 历史分位 '+d.hist_q+'%<br>近20日变化 '+
      '<span class="watch-change">'+signed(d.chg20)+(d.chg20==null?'':' '+d.unit)+'</span> ｜ 截至 '+d.asof+
      '</p><p>'+check+'</p></article>';
  }).join('');
  document.querySelector('[data-expand-driver]')?.addEventListener('click',()=>{
    document.getElementById('driver-review').open=true;
  });

  const highlights=nrHighlights(s.market_divergence);
  const nrWatch=document.getElementById('nr-watch');
  nrWatch.hidden=highlights.length===0;
  nrWatch.innerHTML='<a href="#nr-divergence">NR 关注</a> '+highlights.map(d=>
    d.name+'（分位差 '+signed(d.gap)+' 个百分点 · '+d.direction+'）').join('、');

  const rows=s.core.flatMap(d=>(s.driver_details[d.name]||[]).map(x=>
    '<tr><td>'+indicatorLink(d.sheet,d.name)+'</td><td>'+x.start+' 至 '+x.end+
    '</td><td>'+signed(x.profit_chg)+' '+d.unit+'</td><td>'+x.role+' · '+indicatorLink(x.sheet,x.name)+' '+
    signed(x.chg)+' '+x.unit+(x.note?' · '+x.note:'')+'</td></tr>'));
  document.querySelector('#driver-tbl tbody').innerHTML=rows.join('') ||
    '<tr><td colspan="4">当前没有足够的同期数据。</td></tr>';
  renderUpstreamSpread();
  renderDownstreamOp();
  renderMonthWindow();
}

const spotHistoryGroups=new Map();
const spotHistoryCharts=new Map();

function spotComparisonWindows(asof){
  const [year,month,day]=asof.split('-').map(Number);
  const dateString=(y,m,d)=>new Date(Date.UTC(y,m,d)).toISOString().slice(0,10);
  const clampedDay=(y,m)=>Math.min(day,new Date(Date.UTC(y,m+1,0)).getUTCDate());
  const week=dateString(year,month-1,day-7);
  const previousMonth=dateString(year,month-2,clampedDay(year,month-2));
  const previousYear=dateString(year-1,month-1,clampedDay(year-1,month-1));
  return [['上笔',dateString(year,month-1,day-1)],['上周',week],['上月',previousMonth],['去年同期',previousYear]];
}

function renderSpotValuation(){
  const root=document.getElementById('spot-valuation-body');
  const valuation=P.spot_valuation;
  if(!valuation?.asof || !valuation.structure){
    root.textContent=valuation?.status || '暂无泰混估值数据。';
    return;
  }
  const {near,far,calendar,spot,history}=valuation;
  const monthLabel=({year,month})=>year+' 年 '+month+' 月';
  const nearMonth=monthLabel(valuation.near_delivery);
  const farMonth=monthLabel(valuation.far_delivery);
  const format=new Intl.NumberFormat('zh-CN',{maximumFractionDigits:2});
  const number=(value,signedValue=false)=>value==null?'—':(signedValue&&value>0?'+':'')+format.format(value);
  const hasHistory=Boolean(valuation.history?.dates.length);
  const comparisonWindows=spotComparisonWindows(valuation.asof);
  const changes=(source,metric,value)=>{
    const series=history?.[source]?.[metric];
    if(!hasHistory || value==null) return '';
    const rate=source==='rates';
    const precision=rate?10000:100;
    return '<dl class="spot-changes">'+comparisonWindows.map(([label,target],windowIndex)=>{
      const earliest=new Date(Date.parse(target)-7*86400000).toISOString().slice(0,10);
      const index=series?.values.findLastIndex((point,i)=>{
        const date=history.dates[series.start+i];
        return date<=target && (windowIndex===0 || date>=earliest) && Number.isFinite(point);
      }) ?? -1;
      if(index<0) return '<dt>'+label+'</dt><dd title="暂无同期数据">—</dd>';
      const delta=Math.round((value-series.values[index])*precision)/precision;
      const date=history.dates[series.start+index];
      const color=delta>0?'spot-positive':delta<0?'spot-negative':'';
      const display=rate?(delta>0?'+':'')+delta.toFixed(4):number(delta,true);
      return '<dt>'+label+'</dt><dd class="'+color+'" title="基准日期 '+date+'">'+
        (delta===0?'持平':display)+'</dd>';
    }).join('')+'</dl>';
  };
  const historyLink=(group,name,metric)=>hasHistory
    ? '<button type="button" class="spot-trend-link" data-spot-group="'+group+'" data-spot-metric="'+metric+'">'+name+'</button>'
    : name;
  const table=(group,label,columns,rows)=>'<div class="drivers review-table" tabindex="0" aria-label="'+label+'">'+
    '<table class="spot-table"><thead><tr><th scope="col">项目</th>'+columns.map(c=>'<th scope="col" class="spot-num">'+c+'</th>').join('')+
    '</tr></thead><tbody>'+rows.map(({name,metric,values,spread})=>'<tr><th scope="row">'+historyLink(group,name,metric)+'</th>'+
      values.map((v,i)=>'<td class="spot-num"><span class="'+
        (spread&&v>0?'spot-positive':spread&&v<0?'spot-negative':'')+'">'+number(v,spread)+'</span>'+
        changes(group==='pairs'?['near','far','calendar'][i]:group==='grades'?
          (metric.startsWith('grade_two')?'grade':spot.full_old==null?'whole_market':'whole_old'):group,metric,v)+'</td>'
      ).join('')+'</tr>').join('')+'</tbody></table></div>';
  const pairRow=(name,metric,spread=false)=>{
    const a=near[metric],b=far[metric];
    const gap=calendar[metric] ?? (a==null||b==null?null:Math.round((b-a)*100)/100);
    return {name,metric,values:[a,b,gap],spread};
  };
  const singleRow=(name,metric,value,spread=false)=>({name,metric,values:[value],spread});
  const panel=(group,label,rows,initial)=>hasHistory?spotHistoryPanel(group,label,rows,initial):'';
  const premiumText=(leg,contract)=>{
    const value=leg.usd_cny_minus_nr;
    if(value==null) return contract+' 缺少同日报价，暂无期现比较。';
    const benchmark=contract==='NR01'?'近港美混':'远月美混';
    return benchmark+'未税折算较 '+contract+(value===0?' 持平。':(value<0?' 贴水 ':' 升水 ')+number(Math.abs(value))+' 元/吨。');
  };
  const futuresNote=valuation.futures_asof>valuation.asof
    ? ' 期货已更新至 '+valuation.futures_asof+'，估值仍使用现货报价日的收盘。' : '';
  const missingMix=near.cny_mix==null||far.cny_mix==null?' 人民币泰混缺报价的月份，对应差值留空。':'';
  const wholeNote=spot.full_old==null && spot.full!=null
    ? '<p class="review-label">'+spot.full_header+'暂无同日报价，表内全乳价差采用云南全乳江苏市场价作参考。</p>' : '';
  const monthKey=month=>'month_'+String(month).padStart(2,'0');
  const months=valuation.months.map(({month,price})=>'<li>'+historyLink('months',month+' 月',monthKey(month))+
    '　<strong>'+number(price)+'</strong>'+changes('months',monthKey(month),price)+'</li>').join('');
  const monthRows=MONTHS.map((name,i)=>({name,metric:monthKey(i+1)}));
  const pairRows=[
    pairRow('美混（R 列近港／AA 列远月，美元/吨）','usd'),
    pairRow('美混未税折算（元/吨）','usd_cny'),
    pairRow('美混含税折算（元/吨）','usd_cny_taxed'),
    pairRow('人民币泰混（元/吨）','cny_mix'),
    pairRow('RU01／RU05 收盘（元/吨）','ru'),pairRow('NR01／NR05 收盘（元/吨）','nr'),
    pairRow('美混未税折算 − 对应 NR（元/吨）','usd_cny_minus_nr',true),
    pairRow('内外价差：人民币泰混 − 美混含税折算（元/吨）','domestic_premium',true),
    pairRow('人民币泰混 − RU01／RU05（元/吨）','ru_basis',true),
    pairRow('RU − NR（元/吨）','ru_nr',true),
    pairRow('RU − NR×'+valuation.tax_factor+'（元/吨）','ru_nr_taxed',true)
  ];
  const calendarRows=[
    singleRow('美混（美元/吨）','usd',calendar.usd,true),
    singleRow('美混未税折算（元/吨）','usd_cny',calendar.usd_cny,true),
    singleRow('美混含税折算（元/吨）','usd_cny_taxed',calendar.usd_cny_taxed,true),
    singleRow('人民币泰混远月 − 近月（元/吨）','cny_mix',calendar.cny_mix,true),
    singleRow('RU05 − RU01（元/吨）','ru',calendar.ru,true),
    singleRow('NR05 − NR01（元/吨）','nr',calendar.nr,true),
    singleRow('RU–NR 远近差（元/吨）','ru_nr',calendar.ru_nr,true),
    singleRow('RU01 − RU05（元/吨）','ru_01_minus_05',valuation.ru_01_minus_05,true)
  ];
  const spotRows=[
    {...singleRow(spot.full_label,'full',spot.full),chartName:'全乳价格（按来源）'},
    singleRow('达标标二','grade_two',spot.grade_two),
    singleRow('全乳 − RU05','full_ru05',spot.full_ru05,true),
    singleRow('标二 − RU01','grade_two_ru01',spot.grade_two_ru01,true),
    singleRow('近港美混含税折算 − 全乳','usd_near_full',spot.usd_near_full,true),
    singleRow('近月人民币泰混 − 全乳','cny_near_full',spot.cny_near_full,true)
  ];
  root.innerHTML='<div class="note spot-summary"><strong>估值日期 '+valuation.asof+'</strong>。美元兑人民币中间价 '+
    (valuation.fx==null?'—':valuation.fx.toFixed(4))+changes('rates','fx',valuation.fx)+'。'+futuresNote+'<br>'+
    '<strong>近月 '+nearMonth+'</strong>取报价日所在月的「泰混'+valuation.near_delivery.month+'月」。'+
    '<strong>远月 '+farMonth+'</strong>对应报价月加三，美元报价取 AA 列。'+missingMix+'</div>'+
    '<h3 class="review-title">天胶各合约价格结构（不含税）</h3>'+
    '<div class="spot-curve" id="spot-price-curve" role="img" aria-label="一至十二月 RU、NR 与四条泰混和泰标现货价格序列"></div>'+
    '<p class="review-label">按「wind调用」口径绘图。RU 收盘 ÷ '+valuation.structure.ru_tax_factor+
    '，NR 取收盘，人民币泰混 ÷ '+valuation.tax_factor+'。远月美元点用 AA × '+valuation.structure.usd_rate+
    ' + '+valuation.structure.usd_adjustment+'，近港泰标和泰混用当日中间价。横轴按交割月排列，悬停可查看合约代码和日期。</p>'+
    '<h3 class="review-title">近远月报价与 01／05 合约对照</h3>'+
    '<p class="review-label">'+premiumText(near,'NR01')+premiumText(far,'NR05')+
    ' RU／NR 以 01、05 合约作固定参照。</p>'+
    '<p class="review-label">变化量为当前值减基准值。上笔取上一有效数据日，上周取 7 天前，上月及去年同期取对应日，基准日无数据时最多向前找 7 天。悬停可查看实际对比日期。</p>'+
    (hasHistory?'<p class="review-label">点击项目名或用下拉菜单查看历史走势。近远月随报价日换月，月报价图可按交付月份单独查看。拖动图下滑块可查看更早的记录。</p>':'')+
    table('pairs','近远月报价与固定合约对照',['近月 '+nearMonth,'远月 '+farMonth,'远月 − 近月'],pairRows)+
    panel('pairs','近远月报价与基差走势',pairRows,'ru_basis')+
    (months?'<h3 class="review-title">人民币泰混可用月报价（元/吨）</h3><ul class="spot-months">'+months+'</ul>':'')+
    panel('months','人民币泰混月报价走势',monthRows,monthKey(valuation.near_delivery.month))+
    '<div class="spot-tables"><div><h3 class="review-title">远月 − 近月</h3>'+
    table('calendar','远月减近月',['价差'],calendarRows)+
    panel('calendar','远近月差走势',calendarRows,'cny_mix')+
    '</div><div><h3 class="review-title">全乳与标二对照</h3>'+
    table('grades','全乳与标二对照',['元/吨'],spotRows)+wholeNote+
    panel('grades','全乳与标二走势',spotRows,'full_ru05')+'</div></div>'+
    '<p class="review-label">未税折算 = 美元报价 × 当日中间价。含税折算按工作簿口径 × '+valuation.tax_factor+
    '，未计其他到岸或交割费用。「—」表示当日缺少所需报价。</p>'+
    '<p class="review-label">来源：《橡胶基差和价差.xlsx》。泰混报价取「钢炼调用-泰混现货」AC 列前的现货数据，'+
    '汇率和市场全乳取「钢联-现货 现现价差」，固定合约收盘取「NR RU」，结构图的期货曲线取「wind调用」。</p>';
  if(!hasHistory) return;
  for(const select of root.querySelectorAll('[data-spot-select]')){
    select.addEventListener('change',()=>drawSpotHistory(select.dataset.spotSelect));
  }
  for(const link of root.querySelectorAll('[data-spot-metric]')){
    link.addEventListener('click',()=>{
      const group=link.dataset.spotGroup;
      const select=document.getElementById('history-select-'+group);
      select.value=link.dataset.spotMetric;
      drawSpotHistory(group);
      select.focus({preventScroll:true});
      document.getElementById('spot-history-'+group).scrollIntoView({block:'start'});
    });
  }
}

function spotHistoryPanel(group,label,rows,initial){
  spotHistoryGroups.set(group,rows);
  const selectId='history-select-'+group;
  return '<section class="spot-history" id="spot-history-'+group+'">'+
    '<label for="'+selectId+'">'+label+'<select id="'+selectId+'" data-spot-select="'+group+'">'+
    rows.map(row=>'<option value="'+row.metric+'"'+(row.metric===initial?' selected':'')+'>'+
      (row.chartName||row.name)+'</option>').join('')+'</select></label>'+
    '<div id="history-canvas-'+group+'" class="spot-history-canvas" role="img" aria-label="'+label+'"></div>'+
    '<div id="history-readout-'+group+'" class="spot-history-readout" aria-live="polite"></div></section>';
}

function drawSpotHistory(group){
  const rows=spotHistoryGroups.get(group);
  const {history,spot}=P.spot_valuation;
  const select=document.getElementById('history-select-'+group);
  const canvas=document.getElementById('history-canvas-'+group);
  const row=rows.find(r=>r.metric===select.value);
  if(!row) return;
  let chart=spotHistoryCharts.get(group);
  if(chart && canvas.dataset.metric===row.metric){ chart.resize(); return; }
  const {metric,spread}=row;
  const unit=metric==='usd'?'美元/吨':'元/吨';
  const format=new Intl.NumberFormat('zh-CN',{maximumFractionDigits:2});
  const twoWhole=group==='grades' && !metric.startsWith('grade_two');
  const lines=group==='pairs' ? [
    ['近月',history.near[metric]], ['远月',history.far[metric]]
  ] : twoWhole ? [
    ['云南全乳（江苏市场）',history.whole_market[metric]],
    [spot.full_header,history.whole_old[metric]]
  ] : [[row.chartName||row.name,history[group==='grades'?'grade':group][metric]]];
  const available=lines.filter(([,series])=>series.values.length);
  const readout=document.getElementById('history-readout-'+group);
  readout.innerHTML=lines.map(([name,{start,values}])=>{
    const points=values.flatMap((value,index)=>Number.isFinite(value)?[{value,date:history.dates[start+index]}]:[]);
    if(!points.length) return '<span><strong>'+name+'</strong> 暂无有效报价</span>';
    const last=points.at(-1);
    const previous=points.at(-2);
    const delta=previous ? Math.round((last.value-previous.value)*100)/100 : null;
    const change=delta==null?'': '，较 '+previous.date+' '+(delta===0?'持平':
      '<span class="'+(delta>0?'spot-positive':'spot-negative')+'">'+(delta>0?'+':'')+format.format(delta)+' '+unit+'</span>');
    const valid=points.map(point=>point.value);
    return '<span><strong>'+name+'</strong> '+last.date+' · '+format.format(last.value)+' '+unit+change+
      '。全样本 '+points.length+' 点，范围 '+format.format(Math.min(...valid))+' 至 '+format.format(Math.max(...valid))+'</span>';
  }).join('');
  if(!chart){
    chart=echarts.init(canvas);
    spotHistoryCharts.set(group,chart);
  }
  canvas.dataset.metric=metric;
  canvas.setAttribute('aria-label',(row.chartName||row.name)+'历史走势（'+unit+'）');
  const first=available.length?Math.min(...available.map(([,series])=>series.start)):0;
  const dateLabels=available.length?history.dates.slice(first):[];
  const zoomStart=dateLabels[Math.max(0,dateLabels.length-120)];
  chart.setOption({
    animation:false,
    color:['#2475bd','#d4681d'],
    legend:{top:3,type:'scroll',show:available.length>1},
    grid:{top:38,bottom:41,left:10,right:14,containLabel:true},
    tooltip:{trigger:'axis',confine:true,formatter:points=>{
      if(!points.length) return '';
      return dateLabels[points[0].dataIndex]+'<br>'+points.filter(p=>Number.isFinite(p.value))
        .map(p=>p.marker+p.seriesName+' '+format.format(p.value)+' '+unit).join('<br>');
    }},
    xAxis:{type:'category',data:dateLabels,boundaryGap:false,axisLabel:{hideOverlap:true}},
    yAxis:{type:'value',name:unit,scale:true,axisLabel:{formatter:value=>format.format(value)}},
    dataZoom:available.length?[{type:'inside',startValue:zoomStart},{type:'slider',startValue:zoomStart,height:17,bottom:5}]:[],
    graphic:available.length?[]:[{type:'text',left:'center',top:'middle',style:{text:'暂无有效报价',fill:'#64748b'}}],
    series:available.map(([name,{start,values}],index)=>({
      name,type:'line',data:Array(start-first).fill(null).concat(values),
      connectNulls:false,showSymbol:true,symbol:'circle',symbolSize:3,
      lineStyle:{width:2},emphasis:{focus:'series'},
      markLine:spread && index===0?{silent:true,symbol:'none',label:{show:false},lineStyle:{color:'#94a3b8'},data:[{yAxis:0}]}:undefined,
    })),
  },true);
}

let spotCurve;
function drawSpotCurve(){
  const canvas=document.getElementById('spot-price-curve');
  if(!canvas) return;
  if(spotCurve){ spotCurve.resize(); return; }
  const {structure,near_delivery,far_delivery,asof}=P.spot_valuation;
  const lines=[
    ['RU','ru','#706b6a'],['NR','nr','#2475bd'],['泰混远月折NR','thai_mix','#d4681d'],
    ['混合美金折RMB','usd_mix','#4a8737'],['近港泰标','thai_standard','#344fa5'],['近港泰混','near_mix','#c52222']
  ];
  const fmt=new Intl.NumberFormat('zh-CN',{maximumFractionDigits:2});
  spotCurve=echarts.init(canvas);
  spotCurve.setOption({
    animation:false,
    legend:{top:5,type:'scroll'},
    grid:{top:55,bottom:14,left:15,right:18,containLabel:true},
    tooltip:{trigger:'axis',confine:true,formatter:points=>{
      if(!points.length) return '';
      const index=points[0].dataIndex;
      const month=index+1;
      const rows=points.filter(p=>p.data!=null).map(p=>{
        const key=lines[p.seriesIndex][1];
        const delivery=key==='usd_mix'?far_delivery:near_delivery;
        const year=key==='thai_mix'?near_delivery.year+(month<near_delivery.month?1:0):delivery.year;
        const contract=structure.contracts[key]?.[index] || year+' 年 '+month+' 月';
        return p.marker+p.seriesName+'（'+contract+'） '+fmt.format(p.data)+' 元/吨';
      });
      return month+' 月 · 报价日 '+asof+'<br>'+rows.join('<br>');
    }},
    xAxis:{type:'category',data:MONTHS,axisLabel:{interval:0,hideOverlap:true},splitLine:{show:true,lineStyle:{color:'#eef2f6'}}},
    yAxis:{type:'value',name:'元/吨',scale:true,axisLabel:{formatter:value=>fmt.format(value)}},
    series:lines.map(([name,key,color])=>({
      name,type:'line',data:structure[key],connectNulls:false,symbol:'circle',symbolSize:7,
      lineStyle:{width:2},itemStyle:{color},
    })),
  });
  window.addEventListener('resize',()=>{
    if(document.getElementById('spot-valuation').hidden) return;
    spotCurve.resize();
    for(const chart of spotHistoryCharts.values()) chart.resize();
  });
}

/* 上游原料分流与加工选择分析 */
function renderUpstreamSpread(){
  const rows=Object.entries(P.summary.upstream_spread||{}).map(([name,v])=>{
    const change=v.chg20;
    const direction=change==null ? '样本不足' : change>0 ? '走阔' : change<0 ? '收窄' : '持平';
    return '<tr><td>'+indicatorLink('上游',name)+'</td><td>'+v.latest+' '+v.unit+'</td><td>'+
      v.hist_q+'%</td><td>'+direction+(change==null?'':' '+signed(change)+' '+v.unit)+
      '</td><td>'+v.asof+'</td></tr>';
  });
  if(!rows.length) return;
  document.getElementById('upstream-spread').innerHTML='<h3 class="review-title">上游原料价差</h3>'+
    '<p class="review-label">比较加工经济性前，需确认价差方向、干胶含量折算、加工成本和实际收胶量。</p>'+
    '<div class="drivers review-table" tabindex="0" aria-label="上游原料价差"><table><thead><tr><th>价差</th>'+
    '<th>最新值</th><th>历史分位</th><th>近20日变化</th><th>截至</th></tr></thead><tbody>'+rows.join('')+'</tbody></table></div>';
}

/* 下游轮胎经营 */
const TIRE_METRICS=[
  {key:'profit', label:'理论利润周均', unit:'元/吨', deltaUnit:'元/吨'},
  {key:'util', label:'开工率（全国）', unit:'%', deltaUnit:'个百分点'},
  {key:'out', label:'产量（山东）', unit:'万条', deltaUnit:'万条'},
  {key:'inv', label:'库存天数（山东）', unit:'天', deltaUnit:'天'}
];

function tireObservation(window){
  if(!window?.start) return '同口径样本不足，暂无法判断四周变化。';
  const {profit,util,out,inv}=window.metrics;
  const production=util.chg>0 && out.chg>0 ? '开工和产量均回升' :
    util.chg<0 && out.chg<0 ? '开工和产量均下降' :
    util.chg===0 && out.chg===0 ? '开工和产量均持平' : '开工与产量走势不一致';
  const profitTrend=profit.chg>0 ? '理论利润回升' : profit.chg<0 ? '理论利润下降' : '理论利润持平';
  const inventory=inv.chg>0 ? '库存天数增加' : inv.chg<0 ? '库存天数下降' : '库存天数持平';
  const next=util.chg<0 || out.chg<0 ? '下一期观察开工与产量是否止跌' : '下一期观察开工与产量能否延续';
  const nextInventory=inv.chg>0 ? '以及库存天数是否继续增加。' : '以及库存天数是否回升。';
  return profitTrend+'，'+production+'，'+inventory+'。'+next+'，'+nextInventory;
}

function renderDownstreamOp(){
  const op=P.summary.downstream_op||{};
  const cards=Object.entries(op).map(([t,d])=>{
    const w=d.window;
    const period=w?.end ? '共同周截至 '+w.end+(w.start?'，对照周截至 '+w.start:'，缺少四周前共同观测') : '暂无共同观测周';
    const rows=TIRE_METRICS.map(({key,label,unit,deltaUnit})=>{
      const v=w?.metrics[key];
      const last=d.latest[key];
      const latest=last ? last.asof+' · '+last.value+' '+unit : '—';
      return '<tr><td>'+indicatorLink('下游',d.names[key],label)+'</td><td>'+
        (v ? v.latest+' '+unit : '—')+'</td><td>'+(v?.chg==null?'—':signed(v.chg)+' '+deltaUnit)+
        '</td><td>'+latest+'</td></tr>';
    }).join('');
    return '<article class="movbox"><h4>'+t+'轮胎</h4><p class="review-label">'+period+'</p>'+
      '<div class="analysis">'+tireObservation(w)+'</div>'+
      '<div class="drivers review-table" tabindex="0" aria-label="'+t+'轮胎经营对照"><table><thead><tr>'+
      '<th>指标</th><th>共同周</th><th>四周变化</th><th>最新单项观测</th></tr></thead><tbody>'+rows+'</tbody></table></div></article>';
  });
  if(!cards.length) return;
  document.getElementById('downstream-op').innerHTML='<h3 class="review-title">轮胎经营对照</h3>'+
    '<p class="review-label">理论利润按周内有效观测取均值。开工率为全国口径，产量和库存为山东口径。</p>'+
    '<div class="mov">'+cards.join('')+'</div>';
}

function renderMonthWindow(){
  const arr=P.summary.month_window||[];
  const wm=P.summary.month_window_meta;
  if(!arr.length || !wm) return;
  const years=wm.prior_years || [wm.year-3,wm.year-2,wm.year-1];
  const rows=arr.map(o=>{
    const cell=y=>y in o.values ? o.values[y].toFixed(1)+' <span class="review-label">(n='+o.ns[y]+')</span>' : '—';
    return '<tr><td>'+indicatorLink('下游',o.name)+'</td><td>'+o.unit+'</td><td>'+cell(wm.year)+
      '</td><td>'+o.prev_avg.toFixed(1)+'</td><td>'+signed(Number(o.delta.toFixed(1)))+'</td>'+
      years.map(y=>'<td>'+cell(y)+'</td>').join('')+'</tr>';
  });
  const h='<details class="review-detail"><summary>轮胎月度同期对照 · '+wm.desc+'</summary>'+
    '<p class="review-label">按近三年同月同日窗口对照，n 为实际观测数。'+
    (wm.fallback?'当月样本较少，当前采用上一完整月。':'')+'</p>'+
    '<div class="drivers review-table" tabindex="0" aria-label="轮胎月度同期对照"><table><thead><tr>'+
    '<th>指标</th><th>单位</th><th>当前窗口</th><th>往年均值</th><th>差值</th>'+
    years.map(y=>'<th>'+y+'</th>').join('')+'</tr></thead><tbody>'+rows.join('')+'</tbody></table></div></details>';
  document.getElementById('downstream-op').insertAdjacentHTML('beforeend',h);
}

/* ---------- 指标卡片 + 季节性图 + 历史走势 ---------- */
function renderIndicators(){
  document.getElementById('ind-note').innerHTML =
    '共 '+countInd()+' 个指标，按上游（收益/利润/价差）、中游（加工贸易/盘面）、下游（轮胎/原料/经营）分类；核心利润指标标★。全部指标均给出<b>完整历史走势</b>（<b>真实原始频率</b>：日度指标→日度点、周度经营指标→周度点，不聚合、不插值、不填0）与<b>年度季节性</b>（全部历史年度细线、多年均值、10–90%分位带、当年加粗线、零值线），并附当年均值与历史均值差值、样本年数与截至日期。每个指标另给出最新值、5/20日<b>绝对变化额</b>（优先）与百分比（仅当现值与前值均为正、不跨零时显示）、历史分位、同期季节性分位、历史均值±标准差与异常状态。';
  const root=document.getElementById('segments');
  for(const segk of ['上游','中游','下游']){
    const seg=P.segments[segk];
    const wrap=document.createElement('div'); wrap.className='seg';
    wrap.innerHTML='<h3 style="margin:14px 0 8px;color:#0f4c81;font-size:15px;">'+seg.title+'</h3>';
    const grid=document.createElement('div'); grid.className='grid';
    seg.indicators.forEach(ind=>{
      const card=document.createElement('div'); card.className='card';
      card.id=indicatorId(segk,ind.name);
      const star = ind.is_core?'<span class="core-star">★</span>':'';
      const bd='b-'+ind.cat;
      const st=ind.stats;
      const chg5 = st.chg5==null?'—':((st.chg5>0?'+':'')+st.chg5+' '+ind.unit+(st.show5?' ('+(st.chg5p>0?'+':'')+st.chg5p+'%)':' （%不适用）'));
      const chg20 = st.chg20==null?'—':((st.chg20>0?'+':'')+st.chg20+' '+ind.unit+(st.show20?' ('+(st.chg20p>0?'+':'')+st.chg20p+'%)':' （%不适用：跨零/负值）'));
      const cls5 = (ind.cat==='profit'||ind.cat==='income')?(st.chg5>0?'up':(st.chg5<0?'down':'neutral')):'neutral';
      const cls20 = (ind.cat==='profit'||ind.cat==='income')?(st.chg20>0?'up':(st.chg20<0?'down':'neutral')):'neutral';
      const anomCls = st.anomaly!=='正常区间'?'anom':'';
      const warn = ind.unconfirmed?'<span class="tag warn">口径待确认</span>':'';
      const dq = (ind.excluded_n>0)?('<div class="dq">⚠ 数据质量：该序列含 '+ind.excluded_n+' 个物理不可能异常值（如 2015 年 >100% 的产能利用率），已从统计与图表中显式排除，未静默沿用；未排除部分均值/分位带按 5–95% 截尾展示。源外部工作簿口径未独立核实，建议核对源数据。</div>'):'';
      card.innerHTML =
        '<h3>'+ind.name+star+'<span class="badge '+bd+'">'+CATNAME[ind.cat]+'</span>'+warn+'</h3>'+
        '<div class="stat"><table class="stat"><tr><td>最新值（'+st.latest_date+'）</td><td><b>'+st.latest+'</b> '+ind.unit+'</td></tr>'+
        '<tr><td>5日变化（绝对额优先）</td><td class="'+cls5+'">'+chg5+'</td></tr>'+
        '<tr><td>20日变化（绝对额优先）</td><td class="'+cls20+'">'+chg20+'</td></tr>'+
        '<tr><td>历史分位</td><td>'+st.hist_q+'%</td></tr>'+
        '<tr><td>同期季节性分位</td><td>'+(st.seas_q==null?'样本不足':st.seas_q+'%')+'</td></tr>'+
        '<tr><td>历史均值±标准差</td><td>'+st.mean+' ± '+st.sd+'</td></tr>'+
        '<tr><td>异常状态</td><td class="'+anomCls+'">'+st.anomaly+'</td></tr>'+
        '<tr><td>样本量 / 起始</td><td>'+st.n+' 个 ／ '+st.start+'</td></tr></table></div>'+
        '<div class="analysis">'+ind.analysis+'</div>'+
        '<div class="caliber">口径：'+ind.caliber+'</div>'+
        (dq?dq:'')+
        '<div class="chart"></div>';
      grid.appendChild(card);
      const chd=card.querySelector('.chart');
      setTimeout(()=>drawSeasonal(chd, ind), 0);
      // 全部指标均附加完整历史走势图（真实日度/周度原始频率）
      const hdiv=document.createElement('div'); hdiv.className='hist-chart'; card.appendChild(hdiv);
      const hcap=document.createElement('div'); hcap.className='hist-cap'; card.appendChild(hcap);
      setTimeout(()=>drawHistory(hdiv, ind, hcap), 0);
    });
    wrap.appendChild(grid); root.appendChild(wrap);
  }
}

function drawHistory(el, ind, capEl){
  const ec=echarts.init(el);
  const h=ind.history;
  const freqTxt = h.freq==='周度'?'周度':'日度';
  ec.setOption({
    tooltip:{trigger:'axis', confine:true, valueFormatter:v=>v==null?'-':v},
    grid:{left:6,right:10,top:24,bottom:20,containLabel:true},
    title:{text:'完整历史走势（真实'+freqTxt+'原始频率）', left:'center', textStyle:{fontSize:11,color:'#475569'}},
    xAxis:{type:'category', data:h.dates, axisLabel:{fontSize:9, formatter:v=>v? (freqTxt==='周度'? v.slice(0,10):v.slice(0,7)) : v}},
    yAxis:{type:'value', scale:true, axisLabel:{fontSize:9}},
    series:[{type:'line', data:h.vals, showSymbol:false, lineStyle:{width:1.5,color:'#1f7a8c'},
      areaStyle:{color:'rgba(31,122,140,0.08)'}}]
  });
  window.addEventListener('resize',()=>ec.resize());
  capEl.textContent='真实'+freqTxt+'原始序列（'+h.n+' 个观测点）｜ 缺失留空，不聚合/不插值/不填0 ｜ 截至 '+(freqTxt==='周度'?P.meta.asof_weekly:P.meta.asof_daily);
}

function drawSeasonal(el, ind){
  const ec=echarts.init(el);
  const s=ind.seasonal;
  const series=[];
  s.years.forEach(y=>{
    series.push({name:y+'年', type:'line', data:s.years_series[y], showSymbol:false,
      lineStyle:{width:1,opacity:0.28,color:'#9aa7b1'}, emphasis:{disabled:true}, z:1, silent:true});
  });
  series.push({name:'P10', type:'line', data:s.band10, stack:'band', symbol:'none', lineStyle:{opacity:0}, areaStyle:{opacity:0}, z:2, silent:true, tooltip:{show:false}});
  series.push({name:'P10–P90区间', type:'line', data:s.band90.map((v,i)=> v==null?null:(v-(s.band10[i]||v))), stack:'band', symbol:'none', lineStyle:{opacity:0}, areaStyle:{color:'rgba(31,122,140,0.12)'}, z:2, silent:true});
  series.push({name:'多年均值', type:'line', data:s.mean, showSymbol:false, lineStyle:{width:2.5,color:'#0f4c81'}, z:4});
  const anomalyPoints = s.anomalies.map(a=>({coord:[a[0]-1, s.cur_series[a[0]-1]], value:a[1], itemStyle:{color:'#e11d48'}}));
  series.push({name:s.cur_year+'年(当年)', type:'line', data:s.cur_series, showSymbol:true, symbolSize:5,
    lineStyle:{width:3,color:'#f59e0b'}, itemStyle:{color:'#f59e0b'}, z:6,
    markPoint: anomalyPoints.length?{symbol:'pin',symbolSize:34,data:anomalyPoints,label:{fontSize:9,color:'#fff'}}:undefined});
  const opt={
    tooltip:{trigger:'axis', confine:true, valueFormatter:v=>v==null?'-':v},
    legend:{type:'scroll', top:0, textStyle:{fontSize:10}, data:[s.cur_year+'年(当年)','多年均值','P10–P90区间'].concat(s.years.map(y=>y+'年'))},
    grid:{left:6,right:10,top:34,bottom:6,containLabel:true},
    xAxis:{type:'category', data:MONTHS, boundaryGap:false, axisLabel:{fontSize:10}},
    yAxis:{type:'value', scale:true, axisLabel:{fontSize:10}},
    series:series
  };
  if(s.zero){ opt.series[opt.series.length-1].markLine={silent:true,symbol:'none',lineStyle:{color:'#94a3b8',type:'dashed'},data:[{yAxis:0,label:{formatter:'零值',fontSize:10}}]}; }
  ec.setOption(opt);
  window.addEventListener('resize',()=>ec.resize());
  const histAvg = ind.stats.mean;
  const curAvg = s.cur_avg;
  const diff = (curAvg!=null && histAvg!=null)? (curAvg-histAvg):null;
  const cap = '当年均值 '+(curAvg==null?'-':curAvg)+' ｜ 历史均值 '+histAvg+' ｜ 差 '+(diff==null?'-':((diff>0?'+':'')+diff.toFixed(2)))+
              ' ｜ 历史样本 '+s.years.length+' 年 ｜ 截至 '+P.meta.asof;
  const capEl=document.createElement('div'); capEl.className='seas-cap'; capEl.textContent=cap;
  el.insertAdjacentElement('afterend', capEl);
}

/* ---------- 联动 ---------- */
let curFreq='daily', curMode='level';
function setFreq(f){
  curFreq=f;
  document.querySelectorAll('.controls .btn[data-f]').forEach(b=>b.classList.toggle('active', b.dataset.f===f));
  drawLink();
}
function setMode(m){
  curMode=m;
  document.querySelectorAll('.controls .btn[data-m]').forEach(b=>b.classList.toggle('active', b.dataset.m===m));
  drawLink();
}
function onPairChange(){
  const i=+document.getElementById('pair-sel').value;
  const l=P.linkage[i];
  const m = l.cross_zero ? 'diff' : 'level';
  curMode=m;
  document.querySelectorAll('.controls .btn[data-m]').forEach(b=>b.classList.toggle('active', b.dataset.m===m));
  const f = l.def_freq || 'daily';
  curFreq=f;
  document.querySelectorAll('.controls .btn[data-f]').forEach(b=>b.classList.toggle('active', b.dataset.f===f));
  document.getElementById('lag-sel').value=0;
  drawLink();
}
function initPairSel(){
  const sel=document.getElementById('pair-sel');
  const struct=[], nr=[];
  P.linkage.forEach((l,i)=>(l.group==='nr'?nr:struct).push('<option value="'+i+'">'+l.id+'</option>'));
  sel.innerHTML='<optgroup label="结构响应产业联动（'+struct.length+'组）">'+struct.join('')+'</optgroup>'+
                '<optgroup label="NR盘面联动（'+nr.length+'组）">'+nr.join('')+'</optgroup>';
}

/* 盘面 vs 产业背离扫描 */
function nrHighlights(rows){
  return (rows||[]).filter(d=>d.end && (Math.abs(d.gap)>=30 || d.direction==='反向')).slice(0,3);
}

function renderDivScan(){
  const md=P.summary.market_divergence||[];
  const focused=nrHighlights(md);
  const note=document.getElementById('div-note');
  const el=document.getElementById('div-scan');
  if(!md.length){ note.textContent='暂无可比较的 NR 盘面数据。'; return; }
  note.textContent='分位差＝产业历史分位减去 NR 历史分位。方向用共同日期比较，日度约20天、周度四周。'+
    '方向判断采用各项阈值，NR 为 50 元/吨。优先列出反向项，再按分位差绝对值排序。';
  const table=rows=>'<div class="review-table" tabindex="0" aria-label="NR 分位与近期方向对照"><table>'+
    '<thead><tr><th>产业指标</th><th>共同窗口</th><th>产业 / NR 分位</th><th>分位差</th>'+
    '<th>同期变化与方向</th></tr></thead><tbody>'+rows.map(d=>{
      const name=indicatorLink(d.sheet,d.name);
      if(!d.end) return '<tr><td>'+name+'</td><td colspan="4">暂无足够的共同观测</td></tr>';
      const unit=d.unit==='%' ? '个百分点' : d.unit;
      return '<tr><td>'+name+'</td><td>'+(d.start?d.start+' 至 ':'截至 ')+d.end+'</td>'+
        '<td>'+d.q_ind+'% / '+d.q_nr+'%</td><td class="'+(Math.abs(d.gap)>=30?'divflag gap':'')+'">'+
        signed(d.gap)+' 个百分点</td><td><strong>'+d.direction+'</strong><br>产业 '+signed(d.dchg_ind)+' '+unit+
        '（阈值 '+d.threshold+' '+unit+'）<br>NR '+signed(d.dchg_nr)+' 元/吨</td></tr>';
    }).join('')+'</tbody></table></div>';
  el.innerHTML=(focused.length?table(focused):'<p class="review-label">当前没有达到关注条件的项目。</p>')+
    '<details class="review-detail"><summary>查看全部 '+md.length+' 组对照</summary>'+table(md)+'</details>';
}

/* ---------- 跨指标相关矩阵（核心 10 + NR收盘价，一阶差分相关） ---------- */
let cmMode='weekly', __cmEc=null;
function setCorrMode(m){
  cmMode=m;
  document.querySelectorAll('#cm-controls .btn').forEach(b=>b.classList.toggle('active', b.dataset.cm===m));
  renderCorrMatrix();
}
function renderCorrMatrix(){
  const cm=(P.summary.corr_matrix||{})[cmMode];
  const note=document.getElementById('cm-note');
  const el=document.getElementById('corr-heatmap');
  if(!cm||!cm.labels||cm.labels.length<2){
    note.textContent='相关矩阵样本不足，暂不可用。';
    if(__cmEc)__cmEc.clear(); return;
  }
  note.innerHTML='<b>方法：</b>成员 <b>'+cm.labels.length+'</b> 个（核心 10 指标 + NR收盘价'+(cmMode==='weekly'?'；全员统一聚合到周频（W均值）保证频率一致':'；仅日度指标，周度经营指标因频率不一致不纳入')+'）→ <b>'+cm.transform+'</b> → 皮尔逊相关；仅纳入重叠样本 ≥'+cm.min_overlap+' 的对，不足显示 —；统计周期 '+cm.start+' ~ '+cm.end+'。'+cm.note+'。<b>读法：</b>r 越接近 +1 两者变化越同向（红），越接近 −1 越反向（蓝）；差分相关度量“同涨同跌”的一致性，相关性≠因果。';
  const L=cm.labels, data=[];
  for(let i=0;i<L.length;i++)for(let j=0;j<L.length;j++)data.push([j,i,cm.r[i][j]]);
  if(!__cmEc)__cmEc=echarts.init(el);
  __cmEc.setOption({
    tooltip:{position:'top', confine:true, formatter:function(p){
      const i=p.value[1], j=p.value[0];
      return L[i]+' ↔ '+L[j]+'<br>r='+(cm.r[i][j]==null?'—':cm.r[i][j])+'<br>重叠样本 n='+cm.n[i][j];
    }},
    grid:{left:8,right:8,top:8,bottom:110,containLabel:true},
    xAxis:{type:'category', data:L, axisLabel:{fontSize:9, rotate:55, interval:0}},
    yAxis:{type:'category', data:L, axisLabel:{fontSize:9}, inverse:true},
    visualMap:{min:-1, max:1, calculable:true, orient:'horizontal', left:'center', bottom:0,
      inRange:{color:['#2563eb','#f8fafc','#dc2626']}, textStyle:{fontSize:10}},
    series:[{type:'heatmap', data:data,
      label:{show:true, fontSize:8, formatter:p=>p.value[2]==null?'—':Number(p.value[2]).toFixed(2)},
      itemStyle:{borderColor:'#fff', borderWidth:1},
      emphasis:{itemStyle:{shadowBlur:6, shadowColor:'rgba(0,0,0,0.3)'}}}]
  },true);
}
let lkLineEc, lkLagEc;
function lagUnit(){ return curFreq==='daily'?'日':(curFreq==='monthly'?'月':'期'); }
function drawLink(){
  const i=+document.getElementById('pair-sel').value;
  const l=P.linkage[i];
  const modeObj = l.modes[curMode] || l.modes['level'];
  const f = modeObj.freqs[curFreq];
  const ll = modeObj.leadlag;
  const ls = (modeObj.lag_scan||{})[curFreq];
  const concl = modeObj.concl;
  const corrBox=document.getElementById('lk-corr');
  const typeTag = l.group==='nr'?'<span class="tag nr">盘面联动</span>':'<span class="tag struct">结构响应</span>';
  /* 自定义滞后选择器（随联动对/模式/频率重建，保持用户已选值） */
  const lagSel=document.getElementById('lag-sel');
  const prevLag=+lagSel.value||0;
  if(ls && ls.lags && ls.lags.length){
    let opts='';
    ls.lags.forEach(L=>{
      const lbl = L===0 ? '同步(0'+lagUnit()+')' : 'Y滞后'+L+lagUnit()+'（X领先'+L+'）';
      opts+='<option value="'+L+'"'+(prevLag===L?' selected':'')+'>'+lbl+'</option>';
    });
    lagSel.innerHTML=opts;
  } else {
    lagSel.innerHTML='<option value="">—（该频率未提供滞后扫描）</option>';
  }
  if(!f){
    corrBox.innerHTML='<b>'+l.id+'</b> '+typeTag+'<br><b>样本不足</b><br>该频率下无足够匹配样本（n&lt;3），无法计算相关性。';
    if(lkLineEc)lkLineEc.clear(); if(lkLagEc)lkLagEc.clear(); return;
  }
  const modeTxt = curMode==='level'?'水平值':(curMode==='diff'?'差分(变化额)':'涨跌幅(%)');
  const xName=l.xlabel+' ('+l.unit_x+(curMode==='diff'?'·变化额':(curMode==='return'?'·%':''))+')';
  const yName=l.ylabel+' ('+l.unit_y+(curMode==='diff'?'·变化额':(curMode==='return'?'·%':''))+')';
  let html='<b>'+l.id+'</b> '+typeTag+'<br>X：'+l.xlabel+'（'+l.unit_x+'）<br>Y：'+l.ylabel+'（'+l.unit_y+'）<br>相关系数 r = <b>'+(f.corr==null?'—（不适用）':f.corr)+'</b> ｜ 有效样本 n='+f.n+' ｜ 匹配覆盖率 '+f.coverage+'%<br>统计周期：'+f.start+' ~ '+f.end+' ｜ 日度截至 '+P.meta.asof_daily+' ｜ 周度(经营)截至 '+P.meta.asof_weekly+' ｜ 对齐频率：'+(curFreq==='weekly'?'周度(默认)':curFreq)+'<br>当前对比（已重算）：'+modeTxt+'<br><span class="disclaim">'+l.link_caveat+'</span>';
  if(ls){
    const k=+lagSel.value||0;
    const idx=ls.lags.indexOf(k);
    const r=idx>=0?ls.corrs[idx]:null, n=idx>=0?ls.ns[idx]:null;
    html+='<div class="concl"><b>自定义滞后：Y 滞后 '+k+' '+lagUnit()+'（X 领先 '+k+'）</b><br>r = <b>'+(r==null?'样本不足':r)+'</b> ｜ 有效样本 n='+n+' ｜ 该模式×频率全扫描最优：滞后 '+ls.best_lag+' '+lagUnit()+'（r='+ls.best_corr+'）<br><span class="disclaim">滞后 k = corr(x_t, y_{t-k})；样本量随滞后增大而减少；滞后相关≠因果，不构成价格预测。</span></div>';
  }
  if(concl){ html+='<div class="concl"><b>自动分析结论（'+modeTxt+'，已重算）</b><br>'+concl+'</div>'; }
  corrBox.innerHTML=html;
  if(!lkLineEc) lkLineEc=echarts.init(document.getElementById('lk-line'));
  lkLineEc.setOption({
    tooltip:{trigger:'axis', confine:true},
    legend:{top:0, textStyle:{fontSize:11}, data:[l.xlabel,l.ylabel]},
    grid:{left:8,right:8,top:30,bottom:24,containLabel:true},
    xAxis:{type:'category', data:f.dates, axisLabel:{fontSize:9, formatter:v=>v.slice(0,7)}},
    yAxis:[{type:'value', scale:true, name:xName, nameTextStyle:{fontSize:10}, axisLabel:{fontSize:9}},
           {type:'value', scale:true, name:yName, nameTextStyle:{fontSize:10}, axisLabel:{fontSize:9}}],
    series:[
      {name:l.xlabel, type:'line', data:f.x, showSymbol:false, lineStyle:{width:1.5,color:'#0f4c81'}, yAxisIndex:0},
      {name:l.ylabel, type:'line', data:f.y, showSymbol:false, lineStyle:{width:1.5,color:'#e11d48'}, yAxisIndex:1}
    ]
  }, true);
  if(ll){
    if(!lkLagEc) lkLagEc=echarts.init(document.getElementById('lk-lag'));
    lkLagEc.setOption({
      tooltip:{trigger:'axis', confine:true, formatter:function(ps){const p=ps[0]; const n=ll.ns[p.dataIndex]; return '滞后 '+ll.lags[p.dataIndex]+' 月<br>r='+(p.value==null?'-':p.value)+'<br>样本 n='+n;}},
      grid:{left:8,right:8,top:28,bottom:24,containLabel:true},
      title:{text:'领先滞后（月，'+modeTxt+'，已重算）', left:'center', textStyle:{fontSize:11}},
      xAxis:{type:'category', data:ll.lags.map(x=>(x>0?'X领先'+x:(x<0?'Y领先'+(-x):'同步'))), axisLabel:{fontSize:9, interval:0, rotate:30}},
      yAxis:{type:'value', scale:true, axisLabel:{fontSize:9}, name:'相关系数'},
      series:[{type:'bar', data:ll.corrs.map((c,idx)=>({value:c, n:ll.ns[idx]})), itemStyle:{color:'#3b82c4'},
        markLine: (ll.best_corr==null? undefined : {silent:true, symbol:'none', data:[{yAxis:ll.best_corr, label:{fontSize:10, formatter:'峰值'+ll.best_corr+'@'+(ll.best_lag>0?'X领先'+ll.best_lag:(ll.best_lag<0?'Y领先'+(-ll.best_lag):'同步'))+'月'}}]})}]
    }, true);
  }
}

/* ---------- 页脚 ---------- */
document.getElementById('foot-note').innerHTML =
  '<b>数据来源：</b>上下游利润.xlsx。'+(P.summary.refresh.success?'本次构建已刷新 Excel 外部链接。':'本次构建读取源表已保存的计算值，未在构建时刷新外部链接。')+
  '<br><b>关键口径：</b>轮胎利润为模型计算的理论值，口径待确认；泰国收益币种折算、上游价差方向及干胶含量也需核对。全国产能利用率与山东产量、库存不可直接等价比较。'+
  '<br><b>数据质量：</b>产能利用率超出 0–100% 的异常观测已排除，具体数量见对应指标卡片；缺失值未填 0、未插值。'+
  '<br><b>使用边界：</b>相关性、领先滞后及背离扫描只描述历史样本，不代表因果，也不构成 RU/NR 价格预测。';

/* A chart is first drawn only after its own view is visible. */
const profitView=document.getElementById('profit-dashboard');
const spotView=document.getElementById('spot-valuation');
const profitButton=document.getElementById('profit-view-button');
const spotButton=document.getElementById('spot-view-button');
let profitReady=false;

function switchDashboardView(){
  const showSpot=location.hash==='#spot-valuation';
  const profitWasHidden=profitView.hidden;
  profitView.hidden=showSpot;
  spotView.hidden=!showSpot;
  profitButton.setAttribute('aria-pressed',String(!showSpot));
  spotButton.setAttribute('aria-pressed',String(showSpot));
  if(showSpot){
    drawSpotCurve();
    for(const group of spotHistoryGroups.keys()) drawSpotHistory(group);
  } else if(!profitReady){
    renderSummary();
    renderIndicators();
    renderDivScan();
    renderCorrMatrix();
    initPairSel();
    onPairChange();
    profitReady=true;
  } else if(profitWasHidden){
    for(const node of profitView.querySelectorAll('[_echarts_instance_]')){
      echarts.getInstanceByDom(node)?.resize();
    }
  }
}

profitButton.addEventListener('click',()=>{ location.hash='profit-dashboard'; });
spotButton.addEventListener('click',()=>{ location.hash='spot-valuation'; });
window.addEventListener('hashchange',switchDashboardView);
renderSpotValuation();
switchDashboardView();
</script>
</body>
</html>'''

HTML = HTML.replace('__DATA__', DATA_JSON)
with open(Path(__file__).resolve().parent / '上下游利润_年度季节性图表.html','w',encoding='utf-8') as f:
    f.write(HTML)
print('HTML written, size KB:', round(len(HTML)/1024,1))
