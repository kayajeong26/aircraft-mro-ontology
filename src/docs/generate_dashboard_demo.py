import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
ONTOLOGY_PATH = ROOT_DIR / "data" / "extracted" / "turbine_ontology_pilot.json"
SCM_PATH = ROOT_DIR / "data" / "synthetic_scm" / "mro_supply_chain.json"
SHADOW_PATH = ROOT_DIR / "data" / "extracted" / "scm_shadow_rules.json"
OUT_HTML = ROOT_DIR / "MRO_Dashboard_Demo.html"


def main():
    ontology = json.loads(ONTOLOGY_PATH.read_text(encoding="utf-8"))
    scm = json.loads(SCM_PATH.read_text(encoding="utf-8"))
    shadow = json.loads(SHADOW_PATH.read_text(encoding="utf-8"))

    payload = json.dumps({"ontology": ontology, "scm": scm, "shadow": shadow}, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Aircraft MRO Operational Ontology — Interactive Demo</title>
<style>
  :root {{
    --bg: #090d16;
    --panel: #111827;
    --panel-2: #161f33;
    --border: #243047;
    --text: #e2e8f0;
    --muted: #94a3b8;
    --accent: #3b82f6;
    --accent-soft: rgba(59,130,246,0.14);
    --green: #10b981;
    --green-soft: rgba(16,185,129,0.14);
    --red: #ef4444;
    --red-soft: rgba(239,68,68,0.14);
    --amber: #f59e0b;
    --amber-soft: rgba(245,158,11,0.14);
    --purple: #a855f7;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: radial-gradient(circle at top right, #111c35 0%, var(--bg) 55%);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Malgun Gothic", "Segoe UI", sans-serif;
    line-height: 1.5;
  }}
  .shell {{ max-width: 1360px; margin: 0 auto; padding: 20px 24px 40px; }}
  .topbar {{
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
    gap: 14px; padding-bottom: 16px; border-bottom: 1px solid var(--border);
  }}
  .brand h1 {{ margin: 0; font-size: 20px; letter-spacing: -0.3px; color: #f8fafc; }}
  .brand p {{ margin: 3px 0 0; font-size: 12.5px; color: var(--muted); }}
  .pill-row {{ display: flex; gap: 8px; flex-wrap: wrap; }}
  .pill {{
    font-size: 11px; font-weight: 600; padding: 4px 10px; border-radius: 999px;
    background: var(--panel-2); border: 1px solid var(--border); color: #cbd5e1;
  }}
  .prompt-bar {{
    margin: 14px 0 10px; padding: 14px 16px; background: linear-gradient(135deg, #111c33 0%, #111827 100%);
    border: 1px solid rgba(59,130,246,0.4); border-radius: 12px;
  }}
  .prompt-row {{ display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }}
  .prompt-input {{
    flex: 1; min-width: 260px; background: #090d16; color: var(--text);
    border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px; font-size: 13.5px;
  }}
  .key-input {{
    width: 220px; background: #090d16; color: var(--text);
    border: 1px solid var(--border); border-radius: 8px; padding: 10px 10px; font-size: 12px;
  }}
  .chip-row {{ display: flex; gap: 8px; flex-wrap: wrap; margin-top: 9px; align-items: center; }}
  .chip {{
    font-size: 11.5px; background: var(--panel-2); color: #cbd5e1; border: 1px solid var(--border);
    padding: 4px 10px; border-radius: 999px; cursor: pointer;
  }}
  .chip:hover {{ border-color: var(--accent); color: #fff; }}
  .ai-reply {{
    margin-top: 10px; padding: 10px 13px; border-radius: 8px; font-size: 12.8px;
    background: rgba(59,130,246,0.1); border: 1px solid rgba(59,130,246,0.35); display: none; white-space: pre-line;
  }}
  .controls {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 12px; margin: 16px 0; padding: 14px; background: var(--panel);
    border: 1px solid var(--border); border-radius: 12px;
  }}
  .ctrl label {{ display: block; font-size: 11px; font-weight: 600; color: var(--muted); margin-bottom: 5px; text-transform: uppercase; letter-spacing: 0.4px; }}
  select, input[type="range"] {{
    width: 100%; background: var(--panel-2); color: var(--text);
    border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px; font-size: 13px;
  }}
  .kpis {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 12px; margin-bottom: 16px;
  }}
  .kpi {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 12px;
    padding: 14px 16px;
  }}
  .kpi .k-label {{ font-size: 11.5px; color: var(--muted); }}
  .kpi .k-val {{ font-size: 20px; font-weight: 700; margin: 4px 0 2px; color: #f8fafc; }}
  .kpi .k-sub {{ font-size: 11.5px; color: var(--muted); }}
  .tabs {{ display: flex; gap: 8px; margin-bottom: 14px; border-bottom: 1px solid var(--border); padding-bottom: 10px; }}
  .tab-btn {{
    background: transparent; color: var(--muted); border: 1px solid transparent;
    padding: 8px 14px; border-radius: 8px; font-size: 13px; font-weight: 600; cursor: pointer;
    transition: all 0.15s ease;
  }}
  .tab-btn:hover {{ color: var(--text); background: var(--panel); }}
  .tab-btn.active {{ color: #fff; background: var(--accent-soft); border-color: rgba(59,130,246,0.45); }}
  .tab-pane {{ display: none; }}
  .tab-pane.active {{ display: block; }}
  .grid-2 {{ display: grid; grid-template-columns: 1.15fr 1fr; gap: 16px; }}
  @media (max-width: 960px) {{ .grid-2 {{ grid-template-columns: 1fr; }} }}
  .card {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px;
    margin-bottom: 14px;
  }}
  .card h3 {{ margin: 0 0 12px; font-size: 14.5px; color: #f8fafc; display: flex; align-items: center; gap: 8px; }}
  .step {{
    position: relative; padding: 10px 12px 10px 16px; margin-bottom: 10px;
    background: var(--panel-2); border: 1px solid var(--border); border-left: 3px solid var(--accent);
    border-radius: 8px; font-size: 12.8px;
  }}
  .step.ok {{ border-left-color: var(--green); }}
  .step.warn {{ border-left-color: var(--amber); }}
  .step.halt {{ border-left-color: var(--purple); background: rgba(168,85,247,0.08); }}
  .step-title {{ font-weight: 700; color: #f8fafc; margin-bottom: 3px; display: flex; justify-content: space-between; }}
  .tag {{ font-size: 10.5px; padding: 2px 7px; border-radius: 999px; font-weight: 600; }}
  .tag-green {{ background: var(--green-soft); color: #34d399; }}
  .tag-red {{ background: var(--red-soft); color: #f87171; }}
  .tag-amber {{ background: var(--amber-soft); color: #fbbf24; }}
  .tag-blue {{ background: var(--accent-soft); color: #60a5fa; }}
  .btn-row {{ display: flex; gap: 10px; flex-wrap: wrap; margin-top: 12px; }}
  .btn {{
    border: none; border-radius: 8px; padding: 10px 16px; font-size: 13px; font-weight: 600;
    cursor: pointer; transition: transform 0.1s ease, opacity 0.15s ease;
  }}
  .btn:active {{ transform: scale(0.98); }}
  .btn-primary {{ background: var(--accent); color: #fff; }}
  .btn-outline {{ background: var(--panel-2); color: var(--text); border: 1px solid var(--border); }}
  .toast {{
    margin-top: 10px; padding: 10px 12px; border-radius: 8px; font-size: 12.5px;
    background: var(--green-soft); border: 1px solid rgba(16,185,129,0.4); color: #6ee7b7; display: none;
  }}
  .rej-item {{
    padding: 10px 12px; background: var(--panel-2); border: 1px solid var(--border);
    border-radius: 8px; margin-bottom: 8px; font-size: 12.5px;
  }}
  .svg-wrap {{
    position: relative; height: 520px; background: #070b13; border: 1px solid var(--border);
    border-radius: 10px; overflow: hidden;
  }}
  .legend {{
    position: absolute; top: 10px; left: 10px; z-index: 5; display: flex; gap: 10px; flex-wrap: wrap;
    background: rgba(17,24,39,0.9); border: 1px solid var(--border); padding: 7px 11px; border-radius: 8px; font-size: 11px;
  }}
  .dot {{ display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 4px; }}
  .tooltip {{
    position: absolute; bottom: 10px; left: 10px; right: 10px; background: rgba(17,24,39,0.94);
    border: 1px solid var(--border); padding: 8px 12px; border-radius: 8px; font-size: 12px;
  }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12px; margin-top: 10px; }}
  th, td {{ border-bottom: 1px solid var(--border); padding: 8px 10px; text-align: left; }}
  th {{ color: var(--muted); font-weight: 600; }}
</style>
</head>
<body>
<div class="shell">
  <div class="topbar">
    <div class="brand">
      <h1>✈️ Aircraft MRO Operational Ontology &amp; Human-AI Agent</h1>
      <p>FAA-H-8083-32B (Layer 1) · 현장 암묵지 기반 공급망 (Layer 2) · Human-in-the-Loop 의사결정 (Layer 3)</p>
    </div>
    <div class="pill-row">
      <span class="pill">Interactive Standalone Demo</span>
      <span class="pill">Context-Aware Filtering</span>
      <span class="pill">What-If Cost Simulation</span>
    </div>
  </div>

  <div class="prompt-bar">
    <div class="prompt-row">
      <input id="promptInput" class="prompt-input" type="text" placeholder="자연어로 현장 상황을 입력하세요 (예: HL8022 터빈 블레이드 균열 났는데 16시간 내 출고해야 해)" />
      <input id="apiKeyInput" class="key-input" type="password" placeholder="Gemini API Key (선택 · 미입력시 로컬 파서)" />
      <button id="btnRunPrompt" class="btn btn-primary">✨ 프롬프트 실행</button>
    </div>
    <div class="chip-row">
      <span style="font-size:11px; color:var(--muted);">빠른 예시:</span>
      <span class="chip" data-p="HL8022 터빈 블레이드 응력 균열 발견, 16시간 내 출고(RTS) 필요">HL8022 터빈 블레이드 균열 (16h)</span>
      <span class="chip" data-p="HL7701 자가보유 기체 연료 노즐 점검 필요, 48시간 여유">HL7701 연료 노즐 점검 (48h)</span>
      <span class="chip" data-p="HL8022 연소실 라이너 좌굴(Buckling) 발견, 24시간 내 출고">HL8022 연소실 라이너 좌굴 (24h)</span>
    </div>
    <div id="aiReply" class="ai-reply"></div>
  </div>

  <div class="controls">
    <div class="ctrl">
      <label>대상 항공기 (Tail / Contract Context)</label>
      <select id="selTail"></select>
    </div>
    <div class="ctrl">
      <label>정비 구분 (Line vs Engine Shop)</label>
      <select id="selTier">
        <option value="Line">Line (운항정비 · AOG 대응)</option>
        <option value="Shop">Engine Shop (OVHL · 입고 수리)</option>
      </select>
    </div>
    <div class="ctrl">
      <label>발생 위치 (Main Base vs Remote)</label>
      <select id="selLoc">
        <option value="Main_Base_ICN">Main Base (ICN 정비기지)</option>
        <option value="Remote_Airport">Remote Airport (외지 공항 +18h)</option>
      </select>
    </div>
    <div class="ctrl">
      <label>결함 부품 (Layer 1 Component)</label>
      <select id="selComp"></select>
    </div>
    <div class="ctrl">
      <label>결함 유형 (Failure Mode)</label>
      <select id="selFail"></select>
    </div>
    <div class="ctrl">
      <label>목표 출고 시한 (Target RTS: <span id="rtsLabel">24</span>h)</label>
      <input id="rngRts" type="range" min="8" max="72" step="4" value="24" />
    </div>
  </div>

  <div class="kpis" id="kpiRow"></div>

  <div class="tabs">
    <button class="tab-btn active" data-tab="tab-decision">🎯 에이전트 추론 &amp; 발주 액션 (Human-in-the-Loop)</button>
    <button class="tab-btn" data-tab="tab-graph">🕸️ 온톨로지 관계 지도 (Layer 1 + 2)</button>
    <button class="tab-btn" data-tab="tab-shadow">🕵️ 현장 암묵지 규칙 (Shadow Rules)</button>
  </div>

  <div id="tab-decision" class="tab-pane active">
    <div class="grid-2">
      <div>
        <div class="card">
          <h3>🤖 Agent Reasoning &amp; Gatekeeper Tree</h3>
          <div id="reasoningTree"></div>
          <div class="btn-row">
            <button class="btn btn-primary" id="btnApprove">✅ 추천 발주안 승인 및 PO 발행</button>
            <button class="btn btn-outline" id="btnDer">🛠️ 인간 개입: DER 수리/대체 검토로 전환</button>
          </div>
          <div class="toast" id="actionToast"></div>
        </div>
      </div>
      <div>
        <div class="card">
          <h3>📦 추천 조달안 &amp; 동반 자재·경화 경고</h3>
          <div id="recBox"></div>
          <div id="coReqBox" style="margin-top:12px;"></div>
        </div>
        <div class="card">
          <h3>🚫 시나리오 클러스터: 필터링/반려된 대안</h3>
          <div id="rejBox"></div>
        </div>
      </div>
    </div>
  </div>

  <div id="tab-graph" class="tab-pane">
    <div class="card">
      <h3>FAA 엔지니어링 지식(Layer 1) ↔ 공급망(Layer 2) 통합 그래프</h3>
      <div class="svg-wrap">
        <div class="legend">
          <span><span class="dot" style="background:#10b981"></span>Component</span>
          <span><span class="dot" style="background:#ef4444"></span>FailureMode</span>
          <span><span class="dot" style="background:#f59e0b"></span>Task</span>
          <span><span class="dot" style="background:#a855f7"></span>Tooling</span>
          <span><span class="dot" style="background:#06b6d4"></span>PartNumber (L2)</span>
          <span><span class="dot" style="background:#3b82f6"></span>Supplier (L2)</span>
        </div>
        <svg id="graphSvg" viewBox="0 0 1000 520" style="width:100%;height:100%;"></svg>
        <div class="tooltip" id="graphTooltip">노드 위에 마우스를 올리면 상세 규격과 FAA 교범 출처를 볼 수 있습니다.</div>
      </div>
    </div>
  </div>

  <div id="tab-shadow" class="tab-pane">
    <div class="card">
      <h3>현장 MRO 아티클 + 정비사 커뮤니티에서 추출한 4대 암묵지 규칙</h3>
      <div id="shadowList"></div>
    </div>
  </div>
</div>

<script>
const DATA = {payload};
const {{ ontology, scm, shadow }} = DATA;

const TYPE_COLORS = {{
  System: "#38bdf8",
  Component: "#10b981",
  FailureMode: "#ef4444",
  MaintenanceTask: "#f59e0b",
  Tooling: "#a855f7",
  InspectionCriteria: "#ec4899",
  PartNumber: "#06b6d4",
  Supplier: "#3b82f6"
}};

const selTail = document.getElementById("selTail");
const selTier = document.getElementById("selTier");
const selLoc = document.getElementById("selLoc");
const selComp = document.getElementById("selComp");
const selFail = document.getElementById("selFail");
const rngRts = document.getElementById("rngRts");
const rtsLabel = document.getElementById("rtsLabel");

scm.aircraft_fleet.forEach(a => {{
  const opt = document.createElement("option");
  opt.value = a.tail_number;
  opt.textContent = `${{a.tail_number}} | ${{a.model}} (${{a.ownership}})`;
  selTail.appendChild(opt);
}});
selTail.value = "HL8022";

const mappedCompIds = [...new Set(scm.part_master.filter(p => p.part_type !== "CONSUMABLE").map(p => p.component_id))];
ontology.nodes.filter(n => mappedCompIds.includes(n.id)).forEach(n => {{
  const opt = document.createElement("option");
  opt.value = n.id;
  opt.textContent = `${{n.korean_name}} (${{n.name}})`;
  selComp.appendChild(opt);
}});
selComp.value = "turbine_blade";

ontology.nodes.filter(n => n.type === "FailureMode").forEach(n => {{
  const opt = document.createElement("option");
  opt.value = n.id;
  opt.textContent = `${{n.korean_name}} (${{n.name}})`;
  selFail.appendChild(opt);
}});
selFail.value = "stress_rupture_cracks";

document.querySelectorAll(".tab-btn").forEach(btn => {{
  btn.addEventListener("click", () => {{
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".tab-pane").forEach(p => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(btn.dataset.tab).classList.add("active");
    if (btn.dataset.tab === "tab-graph") renderGraph();
  }});
}});

function evaluate() {{
  const tail = selTail.value;
  const tier = selTier.value;
  const locId = selLoc.value;
  const compId = selComp.value;
  const failId = selFail.value;
  const rtsHours = Number(rngRts.value);
  rtsLabel.textContent = rtsHours;

  const fleet = scm.aircraft_fleet.find(a => a.tail_number === tail);
  const loc = (scm.location_profiles || []).find(l => l.location_id === locId) || {{ handling_surcharge_usd: 0, customs_delay_hours: 0, in_house_shop_available: true, label: "Main Base" }};
  const parts = scm.part_master.filter(p => p.component_id === compId);
  const primary = parts[0];
  const candidatePns = parts.map(p => p.pn);
  const partByPn = Object.fromEntries(scm.part_master.map(p => [p.pn, p]));
  const nodesById = Object.fromEntries(ontology.nodes.map(n => [n.id, n]));

  const compNode = nodesById[compId] || {{}};
  const failNode = nodesById[failId] || {{}};
  const aog = (tier === "Line") && (!primary.mel_deferrable);

  const coChecks = (primary.co_required_pns || []).map(pn => {{
    const p = partByPn[pn] || {{}};
    const inv = scm.warehouse_inventory.find(i => i.pn === pn);
    const qty = inv ? inv.qty : 0;
    const cure = p.cure_time_hours || 0;
    const warn = cure && cure >= rtsHours * 0.4 ? `최소 경화 시간 ${{cure}}시간 필수 -> 목표 RTS(${{rtsHours}}h) 일정 압박` : null;
    return {{ pn, name: p.name, qty, cure, warn, reorder: p.reorder_level || 0 }};
  }});

  const approved = [];
  const rejected = [];

  if (tier === "Shop" && loc.in_house_shop_available && fleet.in_house_engine_capability && primary.in_house_repairable) {{
    const d = primary.in_house_repair_days || 4;
    approved.push({{
      offer_id: "INHOUSE-SHOP",
      supplier_name: "항공사 자체 엔진 Shop (In-house Repair)",
      pn: primary.pn,
      part_type: "IN_HOUSE_REPAIR",
      lead_time_days: d,
      leadH: d * 24,
      shipping_mode: "In_House_Shop_Routing",
      unit_cost_usd: primary.in_house_repair_cost_usd || 6800,
      shipping_cost_usd: 0,
      cert_provided: "FAA_8130_3_DUAL",
      customs_precleared: true,
      aogLoss: 0,
      total: primary.in_house_repair_cost_usd || 6800,
      reasons: []
    }});
  }}

  scm.supplier_offers.filter(o => candidatePns.includes(o.pn)).forEach(o => {{
    const p = partByPn[o.pn];
    const reasons = [];
    if (p.part_type === "PMA" && !fleet.lessor_pma_approved) reasons.push("리스사(Lessor) 계약상 PMA 대체품 장착 불허");
    if (p.part_type === "USM" && !fleet.lessor_usm_approved) reasons.push("리스사 계약상 USM 불허");
    if (o.cert_provided === "COC_ONLY") reasons.push("단순 CoC만 제공(FAA 8130-3 / EASA Form 1 누락) -> 입고 검수 반려");
    else if (fleet.requires_dual_release && o.cert_provided !== "FAA_8130_3_DUAL") reasons.push(`이중 승인 필수 기체이나 ${{o.cert_provided}}만 제공`);
    if (p.part_type === "USM" && !o.traceability_complete) reasons.push("USM Back-to-Birth 이력 추적 불완전");
    if (o.broker_flag && o.fulfillment_reliability < 0.7) reasons.push(`브로커 실물 미보유 리스크 (신뢰도 ${{Math.round(o.fulfillment_reliability*100)}}%)`);

    const leadH = o.lead_time_days * 24 + (loc.customs_delay_hours || 0);
    const surcharge = loc.handling_surcharge_usd || 0;
    const aogLoss = aog ? leadH * fleet.aog_hourly_cost_usd : 0;
    const total = o.unit_cost_usd + o.shipping_cost_usd + surcharge + aogLoss;
    const item = {{ ...o, part_type: p.part_type, leadH, surcharge, aogLoss, total, reasons }};
    if (reasons.length) rejected.push(item); else approved.push(item);
  }});
  approved.sort((a, b) => a.total - b.total);
  const rec = approved[0] || null;

  const holdMonth = primary.unit_holding_cost_per_month_usd || 420;
  const staticYr = 12 * 12 * holdMonth;
  const smartYr = (primary.reorder_level || 2) * 12 * holdMonth;
  const savingsYr = staticYr - smartYr;

  // KPIs
  document.getElementById("kpiRow").innerHTML = `
    <div class="kpi">
      <div class="k-label">운항 상태 (MEL / AOG)</div>
      <div class="k-val" style="color:${{aog ? '#f87171' : '#34d399'}}">${{aog ? 'IMMEDIATE AOG' : 'MEL Deferrable'}}</div>
      <div class="k-sub">${{aog ? '핫섹션 핵심 부품 · 이연 불가' : '이연 가능'}}</div>
    </div>
    <div class="kpi">
      <div class="k-label">리스사 PMA 정책 (${{fleet.ownership}})</div>
      <div class="k-val" style="color:${{fleet.lessor_pma_approved ? '#34d399' : '#fbbf24'}}">${{fleet.lessor_pma_approved ? 'PMA 허용' : 'PMA 불허'}}</div>
      <div class="k-sub">감항 요건: ${{fleet.requires_dual_release ? '8130-3 Dual-Release 필수' : '단일 승인'}}</div>
    </div>
    <div class="kpi">
      <div class="k-label">추천 조달 리드타임</div>
      <div class="k-val">${{rec ? rec.lead_time_days + '일 (' + rec.leadH + 'h)' : '대안 없음'}}</div>
      <div class="k-sub">${{rec ? rec.shipping_mode : 'DER / 특별승인 필요'}}</div>
    </div>
    <div class="kpi">
      <div class="k-label">예상 총 경제적 비용</div>
      <div class="k-val">${{rec ? '$' + rec.total.toLocaleString() : 'N/A'}}</div>
      <div class="k-sub">시간당 AOG 손실 $${{fleet.aog_hourly_cost_usd.toLocaleString()}} 반영</div>
    </div>
  `;

  // Reasoning Tree
  document.getElementById("reasoningTree").innerHTML = `
    <div class="step ok">
      <div class="step-title"><span>1. Layer 1 FAA 교범 탐색</span><span class="tag tag-blue">p.${{(compNode.source_pages||[418]).join(',')}}</span></div>
      <div><strong>${{compNode.korean_name}}</strong> · 결함: ${{failNode.korean_name}} (${{failNode.details || ''}})</div>
    </div>
    <div class="step ${{aog ? 'warn' : 'ok'}}">
      <div class="step-title"><span>2. AOG &amp; 동반 소모품 경화시간 체크</span><span class="tag ${{aog ? 'tag-red' : 'tag-green'}}">${{aog ? 'AOG 확정' : '정상'}}</span></div>
      <div>${{coChecks.map(c => `${{c.pn}} (재고 ${{c.qty}}개)${{c.warn ? ' — ⚠️ ' + c.warn : ''}}`).join('<br>') || '동반 소모품 없음'}}</div>
    </div>
    <div class="step ok">
      <div class="step-title"><span>3. 품질/계약 &amp; 공급망 교차 필터링</span><span class="tag tag-green">통과 ${{approved.length}}건 / 반려 ${{rejected.length}}건</span></div>
      <div>${{rec ? `최적안: <strong>${{rec.supplier_name}}</strong> (${{rec.pn}}, ${{rec.cert_provided}})` : '즉시 발주 가능한 공급처 없음'}}</div>
    </div>
    <div class="step halt">
      <div class="step-title"><span>4. Human-in-the-Loop 승인 중단점</span><span class="tag tag-amber">담당자 확인 대기</span></div>
      <div>실제 PO 발행 전, 아래 버튼으로 <strong>발주 승인</strong> 또는 <strong>DER 수리 검토 전환</strong>을 결정하세요.</div>
    </div>
  `;

  // Recommended Box
  document.getElementById("recBox").innerHTML = rec ? `
    <div class="step ok" style="margin:0;">
      <div class="step-title"><span>${{rec.supplier_name}}</span><span class="tag tag-green">${{rec.part_type}}</span></div>
      <div>품번: <code>${{rec.pn}}</code> · 서류: <code>${{rec.cert_provided}}</code> · 통관사전세팅: <strong>${{rec.customs_precleared}}</strong></div>
      <div style="margin-top:4px;">부품 $${{rec.unit_cost_usd.toLocaleString()}} + 운송 $${{rec.shipping_cost_usd.toLocaleString()}} + AOG손실 $${{rec.aogLoss.toLocaleString()}} = <strong>총 $${{rec.total.toLocaleString()}}</strong></div>
    </div>
  ` : `<div class="step warn">즉시 승인 가능한 공급처가 없습니다. 엔지니어링 DER 수리를 검토하세요.</div>`;

  document.getElementById("coReqBox").innerHTML = coChecks.map(c => `
    <div style="font-size:12.5px; padding:6px 0; border-bottom:1px solid var(--border);">
      • <code>${{c.pn}}</code> (${{c.name}}) — 창고 재고 <strong>${{c.qty}}개</strong> (Reorder 기준: ${{c.reorder}}개)
      ${{c.warn ? `<div style="color:#fbbf24; margin-top:2px;">⏱️ ${{c.warn}}</div>` : ''}}
    </div>
  `).join('') + `
    <div style="margin-top:10px; padding:10px; background:var(--panel-2); border:1px solid var(--border); border-radius:8px; font-size:12px;">
      <strong>📊 Smart Inventory &amp; Global Network 시뮬레이션 (연 120엔진 · 비계획 30% 기준)</strong><br>
      • 과다 재고 보유 시 연간 유지비: $${{staticYr.toLocaleString()}} → Reorder Level(${{primary.reorder_level || 2}}개)+Global Pool 적용 시: <strong>$${{smartYr.toLocaleString()}}</strong> (연 <strong>$${{savingsYr.toLocaleString()}}</strong> 절감)
    </div>
  `;

  document.getElementById("rejBox").innerHTML = rejected.map(r => `
    <div class="rej-item">
      <div style="display:flex; justify-content:space-between; font-weight:600;">
        <span>❌ ${{r.supplier_name}} (${{r.pn}})</span>
        <span style="color:var(--muted)">${{r.lead_time_days}}일 · $${{r.unit_cost_usd.toLocaleString()}}</span>
      </div>
      <div style="color:#fca5a5; margin-top:4px;">${{r.reasons.map(x => '• ' + x).join('<br>')}}</div>
    </div>
  `).join('') || '<div style="color:var(--muted);font-size:12.5px;">반려된 대안 없음</div>';

  const toast = document.getElementById("actionToast");
  toast.style.display = "none";
  document.getElementById("btnApprove").onclick = () => {{
    toast.style.display = "block";
    toast.textContent = rec
      ? `🚀 [PO 발행 시뮬레이션 완료] ${{rec.pn}} -> ${{rec.supplier_name}} (${{rec.shipping_mode}})`
      : "⚠️ 승인 가능한 발주안이 없어 PO를 발행할 수 없습니다.";
  }};
  document.getElementById("btnDer").onclick = () => {{
    toast.style.display = "block";
    toast.textContent = `🛠️ [인간 개입 전환] ${{compNode.korean_name}} 결함에 대해 교체 대신 Blending / DER 수리 검토 워크플로우로 전환했습니다.`;
  }};
}}

function renderGraph() {{
  const svg = document.getElementById("graphSvg");
  const tooltip = document.getElementById("graphTooltip");
  const compId = selComp.value;
  const failId = selFail.value;

  const nodes = ontology.nodes.map(n => ({{
    id: n.id,
    label: n.korean_name || n.name,
    type: n.type,
    color: TYPE_COLORS[n.type] || "#94a3b8",
    details: `${{n.details || ''}} (FAA p.${{(n.source_pages||[]).join(',')}})`,
    active: n.id === compId || n.id === failId
  }}));
  const edges = ontology.edges.map(e => ({{ source: e.source, target: e.target, label: e.relation }}));

  scm.part_master.filter(p => p.component_id === compId).forEach(p => {{
    nodes.push({{ id: p.pn, label: p.pn, type: "PartNumber", color: TYPE_COLORS.PartNumber, details: `${{p.name}} (${{p.part_type}})`, active: true }});
    edges.push({{ source: compId, target: p.pn, label: "MAPPED_TO_PN" }});
    scm.supplier_offers.filter(s => s.pn === p.pn).forEach(s => {{
      nodes.push({{ id: s.offer_id, label: s.supplier_name.slice(0, 18), type: "Supplier", color: TYPE_COLORS.Supplier, details: `${{s.lead_time_days}}일 · $${{s.unit_cost_usd.toLocaleString()}} · ${{s.cert_provided}}`, active: false }});
      edges.push({{ source: s.offer_id, target: p.pn, label: "SUPPLIES" }});
    }});
  }});

  const W = 1000, H = 520;
  const map = {{}};
  nodes.forEach((n, i) => {{
    const ang = (i / nodes.length) * Math.PI * 2;
    const rad = n.active ? 95 : 190;
    n.x = W/2 + Math.cos(ang) * rad * 1.4;
    n.y = H/2 + Math.sin(ang) * rad * 0.9;
    map[n.id] = n;
  }});

  for (let it = 0; it < 110; it++) {{
    for (let i = 0; i < nodes.length; i++) {{
      for (let j = i + 1; j < nodes.length; j++) {{
        const a = nodes[i], b = nodes[j];
        let dx = b.x - a.x, dy = b.y - a.y;
        let d = Math.sqrt(dx*dx + dy*dy) || 1;
        if (d < 135) {{
          const f = (135 - d) * 0.08;
          a.x -= (dx/d)*f; a.y -= (dy/d)*f;
          b.x += (dx/d)*f; b.y += (dy/d)*f;
        }}
      }}
    }}
    edges.forEach(e => {{
      const s = map[e.source], t = map[e.target];
      if (!s || !t) return;
      let dx = t.x - s.x, dy = t.y - s.y;
      let d = Math.sqrt(dx*dx + dy*dy) || 1;
      const f = (d - 120) * 0.04;
      s.x += (dx/d)*f; s.y += (dy/d)*f;
      t.x -= (dx/d)*f; t.y -= (dy/d)*f;
    }});
    nodes.forEach(n => {{
      n.x = Math.max(70, Math.min(W-70, n.x));
      n.y = Math.max(60, Math.min(H-60, n.y));
    }});
  }}

  svg.innerHTML = "";
  edges.forEach(e => {{
    const s = map[e.source], t = map[e.target];
    if (!s || !t) return;
    const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
    line.setAttribute("x1", s.x); line.setAttribute("y1", s.y);
    line.setAttribute("x2", t.x); line.setAttribute("y2", t.y);
    line.setAttribute("stroke", "#334155"); line.setAttribute("stroke-width", "1.4");
    svg.appendChild(line);
  }});
  nodes.forEach(n => {{
    const g = document.createElementNS("http://www.w3.org/2000/svg", "g");
    g.style.cursor = "pointer";
    const c = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    c.setAttribute("cx", n.x); c.setAttribute("cy", n.y);
    c.setAttribute("r", n.active ? 16 : 11);
    c.setAttribute("fill", n.color);
    c.setAttribute("stroke", n.active ? "#ffffff" : "#090d16");
    c.setAttribute("stroke-width", n.active ? "2.5" : "2");
    g.appendChild(c);

    const t = document.createElementNS("http://www.w3.org/2000/svg", "text");
    t.setAttribute("x", n.x); t.setAttribute("y", n.y + (n.active ? 28 : 23));
    t.setAttribute("fill", "#e2e8f0"); t.setAttribute("font-size", "10.5");
    t.setAttribute("text-anchor", "middle");
    t.textContent = n.label;
    g.appendChild(t);

    g.addEventListener("mouseenter", () => {{
      tooltip.innerHTML = `<strong>[${{n.type}}] ${{n.label}}</strong> — ${{n.details}}`;
    }});
    svg.appendChild(g);
  }});
}}

document.getElementById("shadowList").innerHTML = shadow.shadow_rules.map(r => `
  <div class="step" style="margin-bottom:10px;">
    <div class="step-title"><span>[${{r.category}}] ${{r.title}}</span><span class="tag tag-blue">${{(r.sources||[]).join(', ')}}</span></div>
    <div><strong>현장 현실:</strong> ${{r.field_reality}}</div>
    <div style="color:var(--muted); margin-top:4px;"><strong>온톨로지 스펙:</strong> ${{r.ontology_modeling_spec}}</div>
  </div>
`).join('');

[selTail, selTier, selLoc, selComp, selFail, rngRts].forEach(el => el.addEventListener("change", () => {{
  evaluate();
  if (document.getElementById("tab-graph").classList.contains("active")) renderGraph();
}}));
rngRts.addEventListener("input", evaluate);

// Natural Language Prompt + Optional Gemini BYOK
const promptInput = document.getElementById("promptInput");
const apiKeyInput = document.getElementById("apiKeyInput");
const aiReply = document.getElementById("aiReply");

if (localStorage.getItem("mro_gemini_key")) {{
  apiKeyInput.value = localStorage.getItem("mro_gemini_key");
}}
apiKeyInput.addEventListener("change", () => {{
  localStorage.setItem("mro_gemini_key", apiKeyInput.value.trim());
}});

document.querySelectorAll(".chip").forEach(ch => {{
  ch.addEventListener("click", () => {{
    promptInput.value = ch.dataset.p;
    runPrompt();
  }});
}});

function localParsePrompt(text) {{
  const t = text.toLowerCase();
  if (t.includes("7701") || t.includes("자가") || t.includes("737")) selTail.value = "HL7701";
  else if (t.includes("8022") || t.includes("리스") || t.includes("320")) selTail.value = "HL8022";

  if (t.includes("노즐") || t.includes("nozzle")) selComp.value = "fuel_nozzle";
  else if (t.includes("라이너") || t.includes("연소실") || t.includes("liner")) selComp.value = "combustion_chamber_liner";
  else if (t.includes("블레이드") || t.includes("blade")) selComp.value = "turbine_blade";

  if (t.includes("좌굴") || t.includes("buckling")) selFail.value = "buckling";
  else if (t.includes("프레팅") || t.includes("마모") || t.includes("fretting")) selFail.value = "fretting";
  else if (t.includes("팁") || t.includes("curling")) selFail.value = "tip_curling";
  else if (t.includes("균열") || t.includes("crack")) selFail.value = "stress_rupture_cracks";

  const m = text.match(/(\\d+)\\s*(?:시간|h|hr|hrs)/i);
  if (m) {{
    const h = Math.max(8, Math.min(72, Math.round(Number(m[1]) / 4) * 4));
    rngRts.value = h;
  }}
}}

async function runPrompt() {{
  const text = promptInput.value.trim();
  if (!text) return;
  const key = apiKeyInput.value.trim();

  localParsePrompt(text);
  evaluate();
  if (document.getElementById("tab-graph").classList.contains("active")) renderGraph();

  aiReply.style.display = "block";
  if (!key) {{
    aiReply.innerHTML = `<strong>[로컬 스마트 파서 반영 완료]</strong> 기체 <code>${{selTail.value}}</code> · 부품 <code>${{selComp.value}}</code> · 결함 <code>${{selFail.value}}</code> · 목표 RTS <code>${{rngRts.value}}h</code> 기준으로 대시보드를 자동 업데이트했습니다.<br><span style="color:var(--muted)">* 우측 입력칸에 Gemini API Key를 넣으시면 실시간 LLM 실행 브리핑 및 자유 질의응답도 동작합니다.</span>`;
    return;
  }}

  aiReply.textContent = "🤖 Gemini(gemini-3.5-flash-lite)가 현장 상황을 분석하고 실행 지시를 작성 중입니다...";
  try {{
    const sysPrompt = `당신은 항공기 MRO 운영 온톨로지 AI 에이전트입니다. 사용자 질의와 현재 온톨로지/공급망 상태(tail=${{selTail.value}}, component=${{selComp.value}}, failure=${{selFail.value}}, rts=${{rngRts.value}}h)를 바탕으로 3~4줄 이내의 명확한 현장 조치를 한국어로 답변하세요. 데이터: ` + JSON.stringify({{ fleet: scm.aircraft_fleet.find(a=>a.tail_number===selTail.value), offers: scm.supplier_offers.slice(0,5) }});
    const res = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key=${{encodeURIComponent(key)}}`, {{
      method: "POST",
      headers: {{ "Content-Type": "application/json" }},
      body: JSON.stringify({{ contents: [{{ parts: [{{ text: sysPrompt + "\\n\\n사용자 입력: " + text }}] }}] }})
    }});
    const json = await res.json();
    const out = json?.candidates?.[0]?.content?.parts?.[0]?.text;
    aiReply.innerHTML = out ? `<strong>[Gemini AI 실행 브리핑]</strong>\\n${{out}}` : `⚠️ 응답 오류: ${{JSON.stringify(json.error || json)}}`;
  }} catch (err) {{
    aiReply.textContent = "⚠️ Gemini API 호출 중 오류: " + err.message;
  }}
}}

document.getElementById("btnRunPrompt").addEventListener("click", runPrompt);
promptInput.addEventListener("keydown", e => {{ if (e.key === "Enter") runPrompt(); }});

evaluate();
</script>
</body>
</html>
"""

    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Generated standalone interactive demo: {OUT_HTML} ({OUT_HTML.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
