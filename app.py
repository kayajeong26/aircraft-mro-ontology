import json
import os
import sys
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from google import genai

ROOT_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = ROOT_DIR.parent
sys.path.insert(0, str(ROOT_DIR / "src" / "agent"))

from mro_supply_agent import (  # noqa: E402
    ONTOLOGY_PATH,
    SCM_PATH,
    SHADOW_PATH,
    evaluate_supply_chain,
    get_layer1_context,
    load_json,
)

load_dotenv(ROOT_DIR / ".env")
load_dotenv()

st.set_page_config(
    page_title="Aircraft MRO Operational Ontology",
    page_icon="✈️",
    layout="wide",
)

TYPE_COLORS = {
    "System": "#38bdf8",
    "Component": "#22c55e",
    "FailureMode": "#ef4444",
    "MaintenanceTask": "#f59e0b",
    "Tooling": "#a855f7",
    "InspectionCriteria": "#ec4899",
    "PartNumber": "#06b6d4",
    "Supplier": "#6366f1",
}


def render_interactive_graph(ontology: dict, scm: dict, active_component: str, active_failure: str) -> str:
    nodes = []
    edges = []

    for n in ontology.get("nodes", []):
        nid = n["id"]
        is_active = nid in {active_component, active_failure}
        nodes.append({
            "id": nid,
            "label": f"{n.get('korean_name', n['name'])}\n({n['type']})",
            "type": n["type"],
            "color": TYPE_COLORS.get(n["type"], "#94a3b8"),
            "details": n.get("details", ""),
            "active": is_active,
        })

    for e in ontology.get("edges", []):
        edges.append({
            "source": e["source"],
            "target": e["target"],
            "label": e["relation"],
        })

    # Add Layer 2 P/N & Supplier nodes for the active component
    for p in scm.get("part_master", []):
        if p["component_id"] == active_component:
            pn_id = p["pn"]
            nodes.append({
                "id": pn_id,
                "label": f"{pn_id}\n({p['part_type']})",
                "type": "PartNumber",
                "color": TYPE_COLORS["PartNumber"],
                "details": p["name"],
                "active": True,
            })
            edges.append({"source": active_component, "target": pn_id, "label": "MAPPED_TO_PN"})

            for sup in scm.get("supplier_offers", []):
                if sup["pn"] == pn_id:
                    sup_id = sup["offer_id"]
                    nodes.append({
                        "id": sup_id,
                        "label": f"{sup['supplier_name'][:22]}\n({sup['lead_time_days']}d | ${sup['unit_cost_usd']:,})",
                        "type": "Supplier",
                        "color": TYPE_COLORS["Supplier"],
                        "details": f"Cert: {sup['cert_provided']} | Broker: {sup['broker_flag']}",
                        "active": False,
                    })
                    edges.append({"source": sup_id, "target": pn_id, "label": "SUPPLIES"})

    graph_json = json.dumps({"nodes": nodes, "edges": edges}, ensure_ascii=False)

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
      <style>
        body {{ margin: 0; background: #0f172a; color: #e2e8f0; font-family: -apple-system, BlinkMacSystemFont, sans-serif; }}
        #wrap {{ position: relative; width: 100%; height: 540px; border: 1px solid #1e293b; border-radius: 10px; overflow: hidden; }}
        #legend {{ position: absolute; top: 10px; left: 10px; background: rgba(15,23,42,0.88); padding: 8px 12px; border-radius: 8px; border: 1px solid #334155; font-size: 11px; display: flex; gap: 10px; flex-wrap: wrap; z-index: 10; }}
        .dot {{ display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 4px; }}
        #tooltip {{ position: absolute; bottom: 10px; left: 10px; right: 10px; background: rgba(15,23,42,0.92); padding: 8px 12px; border-radius: 8px; border: 1px solid #334155; font-size: 12px; min-height: 20px; }}
        svg {{ width: 100%; height: 100%; cursor: grab; }}
      </style>
    </head>
    <body>
      <div id="wrap">
        <div id="legend">
          <span><span class="dot" style="background:#22c55e"></span>Component</span>
          <span><span class="dot" style="background:#ef4444"></span>FailureMode</span>
          <span><span class="dot" style="background:#f59e0b"></span>Task</span>
          <span><span class="dot" style="background:#a855f7"></span>Tooling</span>
          <span><span class="dot" style="background:#06b6d4"></span>PartNumber (L2)</span>
          <span><span class="dot" style="background:#6366f1"></span>Supplier (L2)</span>
        </div>
        <svg id="graph" viewBox="0 0 1000 540"></svg>
        <div id="tooltip">노드 위에 마우스를 올리거나 드래그하여 연결 관계를 확인하세요.</div>
      </div>
      <script>
        const data = {graph_json};
        const svg = document.getElementById('graph');
        const tooltip = document.getElementById('tooltip');
        const W = 1000, H = 540;

        // Deterministic radial/layered initial layout
        const nodeMap = {{}};
        data.nodes.forEach((n, i) => {{
          const angle = (i / data.nodes.length) * Math.PI * 2;
          const r = n.active ? 90 : 185;
          n.x = W / 2 + Math.cos(angle) * r * 1.4;
          n.y = H / 2 + Math.sin(angle) * r * 0.9;
          n.vx = 0; n.vy = 0;
          nodeMap[n.id] = n;
        }});

        // Simple force simulation (120 iterations)
        for (let iter = 0; iter < 120; iter++) {{
          for (let i = 0; i < data.nodes.length; i++) {{
            for (let j = i + 1; j < data.nodes.length; j++) {{
              const a = data.nodes[i], b = data.nodes[j];
              let dx = b.x - a.x, dy = b.y - a.y;
              let dist = Math.sqrt(dx*dx + dy*dy) || 1;
              if (dist < 140) {{
                const f = (140 - dist) * 0.08;
                a.x -= (dx / dist) * f; a.y -= (dy / dist) * f;
                b.x += (dx / dist) * f; b.y += (dy / dist) * f;
              }}
            }}
          }}
          data.edges.forEach(e => {{
            const s = nodeMap[e.source], t = nodeMap[e.target];
            if (!s || !t) return;
            let dx = t.x - s.x, dy = t.y - s.y;
            let dist = Math.sqrt(dx*dx + dy*dy) || 1;
            const f = (dist - 125) * 0.04;
            s.x += (dx / dist) * f; s.y += (dy / dist) * f;
            t.x -= (dx / dist) * f; t.y -= (dy / dist) * f;
          }});
          data.nodes.forEach(n => {{
            n.x = Math.max(70, Math.min(W - 70, n.x));
            n.y = Math.max(60, Math.min(H - 60, n.y));
          }});
        }}

        function draw() {{
          svg.innerHTML = '';
          data.edges.forEach(e => {{
            const s = nodeMap[e.source], t = nodeMap[e.target];
            if (!s || !t) return;
            const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
            line.setAttribute('x1', s.x); line.setAttribute('y1', s.y);
            line.setAttribute('x2', t.x); line.setAttribute('y2', t.y);
            line.setAttribute('stroke', '#475569');
            line.setAttribute('stroke-width', '1.5');
            svg.appendChild(line);

            const txt = document.createElementNS('http://www.w3.org/2000/svg', 'text');
            txt.setAttribute('x', (s.x + t.x) / 2);
            txt.setAttribute('y', (s.y + t.y) / 2 - 4);
            txt.setAttribute('fill', '#94a3b8');
            txt.setAttribute('font-size', '9');
            txt.setAttribute('text-anchor', 'middle');
            txt.textContent = e.label;
            svg.appendChild(txt);
          }});

          data.nodes.forEach(n => {{
            const g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
            g.style.cursor = 'pointer';

            const c = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
            c.setAttribute('cx', n.x); c.setAttribute('cy', n.y);
            c.setAttribute('r', n.active ? 18 : 13);
            c.setAttribute('fill', n.color);
            c.setAttribute('stroke', n.active ? '#ffffff' : '#0f172a');
            c.setAttribute('stroke-width', n.active ? '3' : '2');
            g.appendChild(c);

            const lines = n.label.split('\\n');
            lines.forEach((l, idx) => {{
              const t = document.createElementNS('http://www.w3.org/2000/svg', 'text');
              t.setAttribute('x', n.x);
              t.setAttribute('y', n.y + (n.active ? 30 : 25) + idx * 12);
              t.setAttribute('fill', idx === 0 ? '#f8fafc' : '#94a3b8');
              t.setAttribute('font-size', idx === 0 ? '11' : '9');
              t.setAttribute('font-weight', idx === 0 ? '600' : '400');
              t.setAttribute('text-anchor', 'middle');
              t.textContent = l;
              g.appendChild(t);
            }});

            g.addEventListener('mouseenter', () => {{
              tooltip.innerHTML = `<strong>[${{n.type}}] ${{n.label.replace('\\n', ' ')}}</strong> — ${{n.details || '세부 설명 없음'}}`;
            }});
            svg.appendChild(g);
          }});
        }}
        draw();
      </script>
    </body>
    </html>
    """


def main():
    ontology = load_json(ONTOLOGY_PATH)
    scm = load_json(SCM_PATH)
    shadow = load_json(SHADOW_PATH)

    st.title("✈️ Aircraft MRO Operational Ontology & Supply Chain Agent")
    st.caption("FAA-H-8083-32B (Layer 1) + 현장 암묵지 기반 공급망 (Layer 2) + AI 발주 의사결정 에이전트 (Layer 3)")

    # Sidebar Controls
    with st.sidebar:
        st.header("🛠️ 시나리오 설정 (Field Input)")
        fleet_options = {
            f"{a['tail_number']} | {a['model']} ({a['ownership']})": a["tail_number"]
            for a in scm["aircraft_fleet"]
        }
        selected_fleet_label = st.selectbox("대상 항공기 (Tail Number)", list(fleet_options.keys()))
        tail_number = fleet_options[selected_fleet_label]

        mapped_comp_ids = sorted({p["component_id"] for p in scm["part_master"] if p["part_type"] != "CONSUMABLE"})
        comp_nodes = {n["id"]: n for n in ontology["nodes"] if n["id"] in mapped_comp_ids}
        comp_options = {
            f"{n['korean_name']} ({n['name']})": nid
            for nid, n in comp_nodes.items()
        }
        selected_comp_label = st.selectbox("결함 부품 (Layer 1 Component)", list(comp_options.keys()))
        component_id = comp_options[selected_comp_label]

        failure_nodes = [n for n in ontology["nodes"] if n["type"] == "FailureMode"]
        fail_options = {f"{n['korean_name']} ({n['name']})": n["id"] for n in failure_nodes}
        selected_fail_label = st.selectbox("결함 유형 (Failure Mode)", list(fail_options.keys()))
        failure_id = fail_options[selected_fail_label]

        qty_needed = st.number_input("필요 수량", min_value=1, max_value=10, value=1)
        target_rts_hours = st.slider("목표 출고 시한 (Target RTS, 시간)", min_value=8, max_value=72, value=24, step=4)

    layer1 = get_layer1_context(ontology, component_id, failure_id)
    scm_eval = evaluate_supply_chain(scm, tail_number, component_id, qty_needed, target_rts_hours)
    ac = scm_eval["aircraft"]
    rec = scm_eval["recommended_offer"]

    # Top KPI Row
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("운항 상태 (AOG 판정)", "IMMEDIATE AOG" if scm_eval["aog_status"] else "MEL Deferrable", "MEL 이연 불가" if scm_eval["aog_status"] else "이연 가능", delta_color="inverse")
    c2.metric("리스사 PMA 승인", "허용 (Allowed)" if ac["lessor_pma_approved"] else "불허 (Restricted)", ac["ownership"])
    c3.metric("추천 공급사 리드타임", f"{rec['lead_time_days']}일 ({rec['lead_time_hours']}h)" if rec else "없음", rec["shipping_mode"] if rec else "수동 검토")
    c4.metric("예상 총 경제적 비용", f"${rec['total_economic_cost_usd']:,}" if rec else "N/A", f"시간당 AOG 손실 ${ac['aog_hourly_cost_usd']:,}")

    tab1, tab2, tab3 = st.tabs(["🎯 발주 의사결정 & 액션 (Layer 3)", "🕸️ 온톨로지 관계 지도 (Layer 1+2)", "🕵️ 현장 암묵지 규칙 (Shadow Rules)"])

    with tab1:
        col_left, col_right = st.columns([1.2, 1])

        with col_left:
            st.subheader("1. 추천 발주안 및 실행 액션")
            if rec:
                st.success(
                    f"**추천 공급사:** {rec['supplier_name']}  \n"
                    f"**품번 / 유형:** `{rec['pn']}` ({rec['part_type']})  \n"
                    f"**인증서류:** `{rec['cert_provided']}` | **통관 사전세팅:** `{rec['customs_precleared']}`  \n"
                    f"**비용 구성:** 부품 ${rec['unit_cost_usd'] * qty_needed:,} + 운송 ${rec['shipping_cost_usd']:,} + AOG 손실 ${rec['estimated_aog_loss_usd']:,} = **총 ${rec['total_economic_cost_usd']:,}**"
                )
                if st.button("✅ 추천 발주안 승인 및 PO 발행 (Simulated Action)", type="primary"):
                    st.toast(f"PO 발행 완료: {rec['pn']} -> {rec['supplier_name']} ({rec['shipping_mode']})", icon="🚀")
            else:
                st.error("현재 기체 정책 및 서류 규정을 통과하는 즉시 발주 가능 공급처가 없습니다. DER 수리/엔지니어링 검토가 필요합니다.")

            st.subheader("2. 필터링(반려)된 대안과 현장 암묵지 사유")
            for rej in scm_eval["rejected_offers"]:
                with st.expander(f"❌ {rej['supplier_name']} | {rej['pn']} ({rej['lead_time_days']}일, ${rej['unit_cost_usd']:,})"):
                    for r in rej["rejection_reasons"]:
                        st.warning(r)

        with col_right:
            st.subheader("3. FAA 교범 근거 및 동반 소모품 체크")
            st.info(
                f"**대상 부품:** {layer1['component'].get('korean_name')} (`{layer1['component'].get('name')}`)  \n"
                f"**결함:** {layer1['failure_mode'].get('korean_name')} — {layer1['failure_mode'].get('details', '')}"
            )
            if layer1["tasks"]:
                st.write("**연관 정비 작업:** " + ", ".join(t["task"]["korean_name"] for t in layer1["tasks"]))
            if layer1["tooling"]:
                st.write("**필요 공구/자재:** " + ", ".join(t["tool"]["korean_name"] for t in layer1["tooling"]))
            if layer1["criteria"]:
                for c in layer1["criteria"]:
                    st.write(f"**FAA 합불 기준:** {c['criteria']['details']}")

            st.markdown("**동반 필요 부품 & 소모품:**")
            for co in scm_eval["co_required_checks"]:
                st.write(f"- `{co['pn']}` ({co['name']}): 창고 재고 **{co['warehouse_qty']}개**")
                if co["cure_warning"]:
                    st.error(f"⏱️ {co['cure_warning']}")

            st.divider()
            if st.button("🤖 Gemini 실행 브리핑 생성"):
                api_key = os.getenv("GEMINI_API_KEY")
                if not api_key:
                    st.error("GEMINI_API_KEY가 설정되어 있지 않습니다.")
                else:
                    with st.spinner("Gemini가 현장 실행 지시를 작성 중입니다..."):
                        client = genai.Client(api_key=api_key)
                        prompt = (
                            "당신은 항공기 MRO 자재·정비 총괄 AI 에이전트입니다. 아래 JSON 분석 결과를 바탕으로 "
                            "현장 정비팀과 자재팀에게 전달할 4줄 이내의 명확한 실행 지시(Action Plan)를 한국어로 작성하세요.\n\n"
                            + json.dumps({"layer1": layer1, "scm_eval": scm_eval}, ensure_ascii=False)
                        )
                        resp = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
                        st.markdown(resp.text.strip())

    with tab2:
        st.subheader("FAA 엔지니어링 지식(Layer 1) ↔ 공급망(Layer 2) 연결 지도")
        html_graph = render_interactive_graph(ontology, scm, component_id, failure_id)
        components.html(html_graph, height=560)
        st.dataframe(ontology["edges"], use_container_width=True)

    with tab3:
        st.subheader("실제 현장 아티클 + Reddit 암묵지에서 추출한 4대 공급망 규칙")
        for rule in shadow.get("shadow_rules", []):
            with st.container(border=True):
                st.markdown(f"#### [{rule['category']}] {rule['title']}")
                st.write(f"**현장 현실:** {rule['field_reality']}")
                st.caption(f"**온톨로지 반영 스펙:** {rule['ontology_modeling_spec']}")
                st.caption(f"출처: {', '.join(rule.get('sources', []))}")


if __name__ == "__main__":
    main()
