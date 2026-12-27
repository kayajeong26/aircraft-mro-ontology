import math
from typing import Any


def solve_ontology_constraints(
    scm: dict[str, Any],
    tail_number: str,
    component_id: str,
    location_id: str = "Main_Base_ICN",
    maintenance_tier: str = "Line",
    target_rts_hours: int = 24,
) -> dict[str, Any]:
    """
    Step 1: Ontology Constraint Solver.
    Filters sourcing paths by aircraft contract, 8130-3 compliance, USM traceability,
    broker risk, location customs/handling, and in-house shop capability.
    Returns feasible paths with (L_eff_hours, C_eff_usd, TAT_hours) and rejected paths.
    """
    fleet = next(a for a in scm["aircraft_fleet"] if a["tail_number"] == tail_number)
    loc = next(
        (l for l in scm.get("location_profiles", []) if l["location_id"] == location_id),
        {"location_id": location_id, "handling_surcharge_usd": 0, "customs_delay_hours": 0, "in_house_shop_available": True},
    )
    parts = [p for p in scm["part_master"] if p["component_id"] == component_id]
    primary = parts[0]
    candidate_pns = {p["pn"] for p in parts}
    part_by_pn = {p["pn"]: p for p in scm["part_master"]}

    aog_active = (maintenance_tier == "Line") and (not primary.get("mel_deferrable", False))
    b_aog = fleet["aog_hourly_cost_usd"] if aog_active else 0

    feasible = []
    rejected = []

    if (
        maintenance_tier == "Shop"
        and loc.get("in_house_shop_available", False)
        and fleet.get("in_house_engine_capability", False)
        and primary.get("in_house_repairable", False)
    ):
        tat_h = primary.get("in_house_repair_days", 4) * 24
        c_eff = primary.get("in_house_repair_cost_usd", 6800)
        feasible.append({
            "path_id": "INHOUSE-SHOP",
            "channel": "InHouseShop",
            "supplier_name": "In-House Engine Shop",
            "pn": primary["pn"],
            "part_type": "IN_HOUSE_REPAIR",
            "L_eff_hours": tat_h,
            "C_eff_usd": c_eff,
            "TAT_hours": tat_h,
            "aog_penalty_usd": 0,
            "total_cost_usd": c_eff,
        })

    for offer in scm["supplier_offers"]:
        if offer["pn"] not in candidate_pns:
            continue
        p_info = part_by_pn[offer["pn"]]
        ptype = p_info["part_type"]
        reasons = []

        if ptype == "PMA" and not fleet["lessor_pma_approved"]:
            reasons.append("Lessor contract forbids PMA")
        if ptype == "USM" and not fleet["lessor_usm_approved"]:
            reasons.append("Lessor contract forbids USM")
        if offer["cert_provided"] == "COC_ONLY":
            reasons.append("Missing FAA 8130-3 / EASA Form 1 (CoC only)")
        elif fleet["requires_dual_release"] and offer["cert_provided"] != "FAA_8130_3_DUAL":
            reasons.append(f"Dual-Release required; got {offer['cert_provided']}")
        if ptype == "USM" and not offer.get("traceability_complete", False):
            reasons.append("Incomplete Back-to-Birth USM traceability")
        if offer.get("broker_flag") and offer.get("fulfillment_reliability", 1.0) < 0.70:
            reasons.append("Low broker fulfillment reliability (<70%)")

        l_eff = offer["lead_time_days"] * 24 + loc.get("customs_delay_hours", 0)
        c_eff = offer["unit_cost_usd"] + offer["shipping_cost_usd"] + loc.get("handling_surcharge_usd", 0)
        aog_pen = b_aog * max(0, l_eff - target_rts_hours) if aog_active else 0
        total = c_eff + aog_pen

        rec = {
            "path_id": offer["offer_id"],
            "channel": offer.get("network_channel", ptype),
            "supplier_name": offer["supplier_name"],
            "pn": offer["pn"],
            "part_type": ptype,
            "L_eff_hours": l_eff,
            "C_eff_usd": c_eff,
            "TAT_hours": l_eff,
            "aog_penalty_usd": aog_pen,
            "total_cost_usd": total,
            "rejection_reasons": reasons,
        }
        if reasons:
            rejected.append(rec)
        else:
            feasible.append(rec)

    feasible.sort(key=lambda x: x["total_cost_usd"])
    return {
        "tail_number": tail_number,
        "location_id": location_id,
        "maintenance_tier": maintenance_tier,
        "aog_active": aog_active,
        "b_aog_usd_per_hr": b_aog,
        "optimal_path": feasible[0] if feasible else None,
        "feasible_paths": feasible,
        "rejected_paths": rejected,
    }


def compute_dynamic_qr_consumable(
    annual_demand_d: float,
    order_cost_s: float,
    holding_cost_h: float,
    predicted_rul_cycles: float,
    lead_time_cycles: float,
    daily_usage_rate: float = 0.25,
) -> dict[str, Any]:
    """
    Step 2A: RUL-Driven Dynamic (Q, R) for consumables.
    EOQ Q* = sqrt(2DS / H); dynamic reorder triggers pre-emptively when predicted RUL <= L_eff.
    """
    q_star = math.sqrt((2.0 * annual_demand_d * order_cost_s) / max(holding_cost_h, 1e-6))
    r_static = math.ceil(daily_usage_rate * (lead_time_cycles / 2.0))
    preemptive_trigger = predicted_rul_cycles <= lead_time_cycles
    r_dyn = max(r_static, 1) if preemptive_trigger else r_static

    return {
        "eoq_q_star": round(q_star, 2),
        "static_reorder_r": r_static,
        "dynamic_reorder_r": r_dyn,
        "predicted_rul_cycles": round(predicted_rul_cycles, 2),
        "l_eff_cycles": round(lead_time_cycles, 2),
        "preemptive_order_triggered": preemptive_trigger,
    }


def compute_commercial_metric_rotable(
    annual_failure_lambda: float,
    in_house_tat_days: float,
    global_network_leff_days: float,
    unit_holding_cost_annual_usd: float,
    target_service_level_z: float = 1.65,
) -> dict[str, Any]:
    """
    Step 2B: Commercial METRIC (S-1, S) using Palm's Theorem.
    E[Pipeline] = lambda * L_eff.
    Compares Classical METRIC (in-house TAT only) vs Commercial METRIC (Global Network L_eff*).
    """
    lam_daily = annual_failure_lambda / 365.0
    pipe_classical = lam_daily * in_house_tat_days
    pipe_commercial = lam_daily * global_network_leff_days

    s_classical = math.ceil(pipe_classical + target_service_level_z * math.sqrt(max(pipe_classical, 1e-6)))
    s_commercial = math.ceil(pipe_commercial + target_service_level_z * math.sqrt(max(pipe_commercial, 1e-6)))

    hold_classical = s_classical * unit_holding_cost_annual_usd
    hold_commercial = s_commercial * unit_holding_cost_annual_usd

    return {
        "annual_failure_lambda": annual_failure_lambda,
        "classical_pipeline_mean": round(pipe_classical, 3),
        "commercial_pipeline_mean": round(pipe_commercial, 3),
        "classical_s_star": s_classical,
        "commercial_s_star": s_commercial,
        "stock_reduction_units": s_classical - s_commercial,
        "classical_holding_usd_yr": round(hold_classical, 2),
        "commercial_holding_usd_yr": round(hold_commercial, 2),
        "annual_holding_savings_usd": round(hold_classical - hold_commercial, 2),
    }
