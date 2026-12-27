import argparse
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

ROOT_DIR = Path(__file__).resolve().parents[2]
WORKSPACE_DIR = ROOT_DIR.parent

load_dotenv(ROOT_DIR / ".env")
load_dotenv()

ONTOLOGY_PATH = ROOT_DIR / "data" / "extracted" / "turbine_ontology_pilot.json"
SHADOW_PATH = ROOT_DIR / "data" / "extracted" / "scm_shadow_rules.json"
SCM_PATH = ROOT_DIR / "data" / "synthetic_scm" / "mro_supply_chain.json"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def get_layer1_context(ontology: dict, component_id: str, failure_mode_id: str) -> dict:
    nodes_by_id = {n["id"]: n for n in ontology.get("nodes", [])}
    comp = nodes_by_id.get(component_id, {})
    failure = nodes_by_id.get(failure_mode_id, {})

    related_tasks = []
    related_tooling = []
    related_criteria = []

    for e in ontology.get("edges", []):
        src, rel, tgt = e["source"], e["relation"], e["target"]
        if src == component_id or tgt == component_id:
            other_id = tgt if src == component_id else src
            other = nodes_by_id.get(other_id, {})
            if other.get("type") == "MaintenanceTask":
                related_tasks.append({"task": other, "evidence": e["evidence"]})
            elif other.get("type") == "Tooling":
                related_tooling.append({"tool": other, "evidence": e["evidence"]})
            elif other.get("type") == "InspectionCriteria":
                related_criteria.append({"criteria": other, "evidence": e["evidence"]})

    # Also grab tools/criteria linked to those tasks
    task_ids = {t["task"]["id"] for t in related_tasks}
    for e in ontology.get("edges", []):
        if e["source"] in task_ids:
            tgt_node = nodes_by_id.get(e["target"], {})
            if tgt_node.get("type") == "Tooling" and tgt_node["id"] not in {x["tool"]["id"] for x in related_tooling}:
                related_tooling.append({"tool": tgt_node, "evidence": e["evidence"]})
            elif tgt_node.get("type") == "InspectionCriteria" and tgt_node["id"] not in {x["criteria"]["id"] for x in related_criteria}:
                related_criteria.append({"criteria": tgt_node, "evidence": e["evidence"]})

    return {
        "component": comp,
        "failure_mode": failure,
        "tasks": related_tasks,
        "tooling": related_tooling,
        "criteria": related_criteria,
    }


def evaluate_supply_chain(
    scm: dict,
    tail_number: str,
    component_id: str,
    qty_needed: int,
    target_rts_hours: int,
    location_id: str = "Main_Base_ICN",
    maintenance_tier: str = "Line",
) -> dict:
    fleet = next((a for a in scm["aircraft_fleet"] if a["tail_number"] == tail_number), None)
    if not fleet:
        raise ValueError(f"Unknown tail_number: {tail_number}")

    loc = next((l for l in scm.get("location_profiles", []) if l["location_id"] == location_id), {
        "location_id": "Main_Base_ICN", "label": "Main Base", "handling_surcharge_usd": 0, "customs_delay_hours": 0, "in_house_shop_available": True
    })

    parts = [p for p in scm["part_master"] if p["component_id"] == component_id]
    if not parts:
        raise ValueError(f"No part_master entries for component_id: {component_id}")

    primary_part = parts[0]
    candidate_pns = [p["pn"] for p in parts]
    part_by_pn = {p["pn"]: p for p in scm["part_master"]}

    # 1. MEL & AOG Check (Line vs Shop distinction from MRO VP feedback)
    mel_deferrable = primary_part.get("mel_deferrable", False)
    aog_status = (maintenance_tier == "Line") and (not mel_deferrable)

    # 2. Local Warehouse Inventory & Reorder Level Check
    local_stock = [
        inv for inv in scm["warehouse_inventory"]
        if inv["pn"] in candidate_pns and inv["qty"] >= qty_needed
    ]

    # 3. Co-required parts & Consumable Cure Time Check
    co_required_checks = []
    for co_pn in primary_part.get("co_required_pns", []):
        co_part = part_by_pn.get(co_pn, {})
        inv = next((i for i in scm["warehouse_inventory"] if i["pn"] == co_pn), None)
        stock_qty = inv["qty"] if inv else 0
        reorder_lvl = co_part.get("reorder_level", 0)
        cure_hrs = co_part.get("cure_time_hours", 0)
        cure_warning = None
        if cure_hrs and cure_hrs >= target_rts_hours * 0.4:
            cure_warning = f"경화 시간 {cure_hrs}시간 필수 -> 목표 RTS({target_rts_hours}h) 일정 압박 주의"
        co_required_checks.append({
            "pn": co_pn,
            "name": co_part.get("name"),
            "warehouse_qty": stock_qty,
            "reorder_level": reorder_lvl,
            "below_reorder": stock_qty <= reorder_lvl,
            "sufficient": stock_qty >= 1,
            "cure_time_hours": cure_hrs,
            "cure_warning": cure_warning,
        })

    # 4. Evaluate Supplier Offers + In-House Shop Option
    approved_offers = []
    rejected_offers = []

    if (
        maintenance_tier == "Shop"
        and loc.get("in_house_shop_available", False)
        and fleet.get("in_house_engine_capability", False)
        and primary_part.get("in_house_repairable", False)
    ):
        lead_h = primary_part.get("in_house_repair_days", 4) * 24
        approved_offers.append({
            "offer_id": "INHOUSE-SHOP",
            "supplier_name": "항공사 자체 엔진 Shop (In-house Repair)",
            "pn": primary_part["pn"],
            "part_type": "IN_HOUSE_REPAIR",
            "lead_time_days": primary_part.get("in_house_repair_days", 4),
            "lead_time_hours": lead_h,
            "shipping_mode": "In_House_Shop_Routing",
            "unit_cost_usd": primary_part.get("in_house_repair_cost_usd", 6800),
            "shipping_cost_usd": 0,
            "cert_provided": "FAA_8130_3_DUAL",
            "customs_precleared": True,
            "estimated_aog_loss_usd": 0,
            "total_economic_cost_usd": primary_part.get("in_house_repair_cost_usd", 6800) * qty_needed,
            "rejection_reasons": [],
        })

    for offer in scm["supplier_offers"]:
        if offer["pn"] not in candidate_pns:
            continue
        p_info = part_by_pn[offer["pn"]]
        ptype = p_info["part_type"]
        reasons = []

        if ptype == "PMA" and not fleet["lessor_pma_approved"]:
            reasons.append("리스사(Lessor) 계약상 PMA 대체품 장착 불허")
        if ptype == "USM" and not fleet["lessor_usm_approved"]:
            reasons.append("리스사(Lessor) 계약상 USM 장착 불허")

        cert = offer["cert_provided"]
        if cert == "COC_ONLY":
            reasons.append("단순 CoC만 제공(FAA 8130-3/EASA Form 1 누락) -> 입고 검수 반려 대상")
        elif fleet["requires_dual_release"] and cert != "FAA_8130_3_DUAL":
            reasons.append(f"이중 승인(Dual Release) 필수 기체이나 {cert}만 제공")

        if ptype == "USM" and not offer.get("traceability_complete", False):
            reasons.append("USM Back-to-Birth 이력 추적 불완전 -> 엔지니어 승인 불가")

        if offer.get("broker_flag") and offer.get("fulfillment_reliability", 1.0) < 0.7:
            reasons.append(f"브로커 실물 재고 미보유 리스크(신뢰도 {offer['fulfillment_reliability']:.0%})")

        lead_hours = offer["lead_time_days"] * 24 + loc.get("customs_delay_hours", 0)
        surcharge = loc.get("handling_surcharge_usd", 0)
        aog_cost = lead_hours * fleet["aog_hourly_cost_usd"] if aog_status else 0
        total_cost = (offer["unit_cost_usd"] * qty_needed) + offer["shipping_cost_usd"] + surcharge + aog_cost

        entry = {
            **offer,
            "part_type": ptype,
            "lead_time_hours": lead_hours,
            "location_surcharge_usd": surcharge,
            "estimated_aog_loss_usd": aog_cost,
            "total_economic_cost_usd": total_cost,
            "rejection_reasons": reasons,
        }
        if reasons:
            rejected_offers.append(entry)
        else:
            approved_offers.append(entry)

    approved_offers.sort(key=lambda x: x["total_economic_cost_usd"])

    # 5. Smart Inventory vs Static Stock Annual Simulation (120 engines/yr, 30% unscheduled)
    params = scm.get("metadata", {}).get("field_calibration_params", {})
    annual_engines = params.get("fleet_engine_shop_volume_per_year", 120)
    unsched_events = int(annual_engines * params.get("unscheduled_removal_share", 0.30))
    static_holding_yr = 12 * 12 * primary_part.get("unit_holding_cost_per_month_usd", 420)  # 12 spare sets held
    smart_holding_yr = primary_part.get("reorder_level", 2) * 12 * primary_part.get("unit_holding_cost_per_month_usd", 420)

    return {
        "aircraft": fleet,
        "location": loc,
        "maintenance_tier": maintenance_tier,
        "aog_status": aog_status,
        "local_stock_available": len(local_stock) > 0,
        "co_required_checks": co_required_checks,
        "recommended_offer": approved_offers[0] if approved_offers else None,
        "approved_offers": approved_offers,
        "rejected_offers": rejected_offers,
        "smart_inventory_sim": {
            "annual_engine_removals": annual_engines,
            "unscheduled_events_30pct": unsched_events,
            "static_annual_holding_usd": static_holding_yr,
            "smart_reorder_holding_usd": smart_holding_yr,
            "annual_holding_savings_usd": static_holding_yr - smart_holding_yr,
        },
    }


def print_report(layer1: dict, scm_eval: dict, use_llm: bool):
    comp = layer1["component"]
    fail = layer1["failure_mode"]
    ac = scm_eval["aircraft"]

    print("=" * 72)
    print(f"[MRO AI AGENT DECISION BRIEF] Tail: {ac['tail_number']} ({ac['model']} | {ac['ownership']})")
    print("=" * 72)
    print(f"1. 결함 진단 (Layer 1 FAA 교범): {comp.get('korean_name')} ({comp.get('name')})")
    print(f"   - 고장 유형: {fail.get('korean_name')} ({fail.get('name')}) -> {fail.get('details')}")
    print(f"   - AOG 판정: {'[IMMEDIATE AOG] MEL 이연 불가 (핫섹션 핵심 부품)' if scm_eval['aog_status'] else 'MEL 이연 가능'}")

    if layer1["tasks"]:
        print("   - 필요 정비 작업:", ", ".join(t["task"]["korean_name"] for t in layer1["tasks"]))
    if layer1["tooling"]:
        print("   - 필요 공구/자재:", ", ".join(t["tool"]["korean_name"] for t in layer1["tooling"]))
    if layer1["criteria"]:
        print("   - FAA 합불 기준:", "; ".join(c["criteria"]["details"] for c in layer1["criteria"]))

    print("\n2. 동반 필요 부품 및 소모품 체크 (Layer 2 + Shadow Rules):")
    for co in scm_eval["co_required_checks"]:
        status = f"재고 {co['warehouse_qty']}개 확보" if co["sufficient"] else "재고 부족(발주 필요)"
        print(f"   - {co['pn']} ({co['name']}): {status}")
        if co["cure_warning"]:
            print(f"     [!] 경고: {co['cure_warning']}")

    print("\n3. 공급망 발주 의사결정:")
    rec = scm_eval["recommended_offer"]
    if rec:
        print(f"   >>> [추천 발주안] {rec['supplier_name']} | {rec['pn']} ({rec['part_type']})")
        print(f"       운송모드: {rec['shipping_mode']} | 리드타임: {rec['lead_time_days']}일 ({rec['lead_time_hours']}h)")
        print(f"       인증서류: {rec['cert_provided']} | 통관사전세팅: {rec['customs_precleared']}")
        print(f"       총 경제적 비용(부품+운송+AOG손실): ${rec['total_economic_cost_usd']:,}")
    else:
        print("   >>> [경고] 즉시 승인 가능한 공급처가 없습니다. 엔지니어링/DER 수리 검토 필요.")

    print("\n4. 필터링(반려)된 대안 및 현장 암묵지 사유:")
    for rej in scm_eval["rejected_offers"]:
        print(f"   - [X] {rej['supplier_name']} ({rej['pn']}, {rej['lead_time_days']}일, ${rej['unit_cost_usd']:,})")
        for r in rej["rejection_reasons"]:
            print(f"         사유: {r}")

    if use_llm and os.getenv("GEMINI_API_KEY"):
        print("\n5. AI 에이전트 종합 실행 브리핑 (Gemini):")
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        prompt = (
            "당신은 항공기 MRO 자재·정비 총괄 AI 에이전트입니다. 아래 JSON 분석 결과를 바탕으로 "
            "현장 정비팀과 자재팀에게 전달할 4줄 이내의 명확한 실행 지시(Action Plan)를 한국어로 작성하세요.\n\n"
            + json.dumps({"layer1": layer1, "scm_eval": scm_eval}, ensure_ascii=False)
        )
        resp = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
        print(resp.text.strip())


def main():
    parser = argparse.ArgumentParser(description="Aircraft MRO Supply Chain AI Agent")
    parser.add_argument("--tail", default="HL8022", help="Aircraft tail number (HL7701 or HL8022)")
    parser.add_argument("--component", default="turbine_blade", help="Layer 1 component ID")
    parser.add_argument("--failure", default="stress_rupture_cracks", help="Layer 1 failure mode ID")
    parser.add_argument("--qty", type=int, default=1, help="Quantity needed")
    parser.add_argument("--rts-hours", type=int, default=24, help="Target Return-to-Service hours")
    parser.add_argument("--no-llm", action="store_true", help="Skip Gemini summary call")
    args = parser.parse_args()

    ontology = load_json(ONTOLOGY_PATH)
    scm = load_json(SCM_PATH)

    layer1 = get_layer1_context(ontology, args.component, args.failure)
    scm_eval = evaluate_supply_chain(scm, args.tail, args.component, args.qty, args.rts_hours)
    print_report(layer1, scm_eval, use_llm=not args.no_llm)


if __name__ == "__main__":
    main()
