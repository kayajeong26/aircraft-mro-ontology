import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "telemetry"))
sys.path.insert(0, str(ROOT_DIR / "src" / "agent"))

from edge_quantize_onnx import OnlineInferencePipeline  # noqa: E402
from metric_optimizer import (  # noqa: E402
    compute_commercial_metric_rotable,
    compute_dynamic_qr_consumable,
    solve_ontology_constraints,
)
from sql_feature_store import load_fd001_raw  # noqa: E402

SCM_PATH = ROOT_DIR / "data" / "synthetic_scm" / "mro_supply_chain.json"
ONTOLOGY_PATH = ROOT_DIR / "data" / "extracted" / "turbine_ontology_pilot.json"
SIM_OUT = ROOT_DIR / "data" / "extracted" / "simulation_results.json"


def run_30day_fleet_simulation() -> dict:
    scm = json.loads(SCM_PATH.read_text(encoding="utf-8"))
    ontology = json.loads(ONTOLOGY_PATH.read_text(encoding="utf-8"))
    _, test_df, rul_true = load_fd001_raw()
    pipe = OnlineInferencePipeline()

    # 10 representative FD001 engines across Main Base & Remote Airport, Line & Shop
    scenarios = [
        {"unit_id": 31, "tail": "HL8022", "loc": "Remote_Airport", "tier": "Line"},
        {"unit_id": 34, "tail": "HL7701", "loc": "Main_Base_ICN", "tier": "Line"},
        {"unit_id": 81, "tail": "HL8022", "loc": "Main_Base_ICN", "tier": "Line"},
        {"unit_id": 42, "tail": "HL7701", "loc": "Main_Base_ICN", "tier": "Shop"},
        {"unit_id": 68, "tail": "HL8022", "loc": "Remote_Airport", "tier": "Line"},
        {"unit_id": 76, "tail": "HL7701", "loc": "Remote_Airport", "tier": "Line"},
        {"unit_id": 91, "tail": "HL7701", "loc": "Main_Base_ICN", "tier": "Shop"},
        {"unit_id": 20, "tail": "HL8022", "loc": "Main_Base_ICN", "tier": "Line"},
        {"unit_id": 56, "tail": "HL7701", "loc": "Main_Base_ICN", "tier": "Line"},
        {"unit_id": 100, "tail": "HL8022", "loc": "Main_Base_ICN", "tier": "Line"},
    ]

    # Commercial METRIC comparison (120 engines/yr fleet, 30% unscheduled = 36 events/yr)
    metric_res = compute_commercial_metric_rotable(
        annual_failure_lambda=36.0,
        in_house_tat_days=28.0,
        global_network_leff_days=2.0,
        unit_holding_cost_annual_usd=5040.0,
        target_service_level_z=1.65,
    )

    events = []
    baseline_total_cost = 0.0
    proposed_total_cost = 0.0
    baseline_aog_hours = 0.0
    proposed_aog_hours = 0.0
    preemptive_catches = 0

    for sc in scenarios:
        uid = sc["unit_id"]
        buf = test_df[test_df["unit_id"] == uid].copy()
        # Assume 2 cycles/day -> 4 days = 8 cycles threshold for pre-emptive ordering
        l_eff_cycles = 8.0
        l0 = pipe.predict_from_buffer(buf, l_eff_cycles=l_eff_cycles)
        pred_rul = l0["predicted_rul_cycles"]
        true_rul = float(rul_true[uid - 1])

        # Step 1 Ontology Solver
        sol = solve_ontology_constraints(
            scm,
            tail_number=sc["tail"],
            component_id="turbine_blade",
            location_id=sc["loc"],
            maintenance_tier=sc["tier"],
            target_rts_hours=24,
        )
        opt = sol["optimal_path"]

        # Step 2A Consumable EOQ / Dynamic (Q, R)
        qr = compute_dynamic_qr_consumable(
            annual_demand_d=120.0,
            order_cost_s=150.0,
            holding_cost_h=120.0,
            predicted_rul_cycles=pred_rul,
            lead_time_cycles=16.0,
        )

        # Baseline (Reactive): waits until failure -> forced AOG + 48h quarantine risk if unvetted
        b_aog_h = 48.0 if sc["tier"] == "Line" else 0.0
        if sc["loc"] == "Remote_Airport" and sc["tier"] == "Line":
            b_aog_h += 18.0
        b_cost = 33800.0 + b_aog_h * sol["b_aog_usd_per_hr"]

        # Proposed (Layer 0 + Ontology + Global Pool):
        # If predicted_rul <= 20 cycles (detected in advance!), pre-emptive arrival eliminates AOG downtime
        is_preemptive = pred_rul <= 20.0 and sc["tier"] == "Line"
        if is_preemptive:
            preemptive_catches += 1
            p_aog_h = 0.0
            p_cost = opt["C_eff_usd"]  # Zero AOG loss due to pre-emptive Global Pool order
        else:
            p_aog_h = max(0, opt["L_eff_hours"] - 24) if sol["aog_active"] else 0.0
            p_cost = opt["total_cost_usd"]

        baseline_total_cost += b_cost
        proposed_total_cost += p_cost
        baseline_aog_hours += b_aog_h
        proposed_aog_hours += p_aog_h

        events.append({
            "unit_id": uid,
            "tail": sc["tail"],
            "location": sc["loc"],
            "tier": sc["tier"],
            "true_rul": true_rul,
            "predicted_rul_int8": pred_rul,
            "preemptive_caught": is_preemptive,
            "eoq_q_star": qr["eoq_q_star"],
            "selected_channel": opt["channel"],
            "selected_pn": opt["pn"],
            "baseline_cost_usd": round(b_cost, 2),
            "proposed_cost_usd": round(p_cost, 2),
        })

    summary = {
        "fleet_size_simulated": len(scenarios),
        "preemptive_rul_catches": preemptive_catches,
        "baseline_total_cost_usd": round(baseline_total_cost, 2),
        "proposed_total_cost_usd": round(proposed_total_cost, 2),
        "total_cost_savings_usd": round(baseline_total_cost - proposed_total_cost, 2),
        "cost_reduction_pct": round((1.0 - proposed_total_cost / baseline_total_cost) * 100.0, 1),
        "baseline_aog_hours": baseline_aog_hours,
        "proposed_aog_hours": proposed_aog_hours,
        "commercial_metric_comparison": metric_res,
        "events": events,
    }

    SIM_OUT.parent.mkdir(parents=True, exist_ok=True)
    SIM_OUT.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print("=== 30-Day E2E MRO Simulation (Layer 0 ONNX INT8 -> Ontology -> Commercial METRIC) ===")
    print(f"Engines Simulated       : {summary['fleet_size_simulated']}")
    print(f"Pre-emptive RUL Catches : {summary['preemptive_rul_catches']}")
    print(f"Baseline AOG Hours      : {summary['baseline_aog_hours']:.1f} h  -> Proposed: {summary['proposed_aog_hours']:.1f} h")
    print(f"Baseline Total Cost     : ${summary['baseline_total_cost_usd']:,.2f}")
    print(f"Proposed Total Cost     : ${summary['proposed_total_cost_usd']:,.2f}")
    print(f"Net Savings             : ${summary['total_cost_savings_usd']:,.2f} ({summary['cost_reduction_pct']}% reduction)")
    print("\n=== Commercial METRIC (S-1, S) Stock Optimization (120 engines/yr, 30% unscheduled) ===")
    print(f"Classical METRIC S* (In-house TAT 28d) : {metric_res['classical_s_star']} units (${metric_res['classical_holding_usd_yr']:,.0f}/yr)")
    print(f"Commercial METRIC S* (Global Pool 2d)  : {metric_res['commercial_s_star']} units (${metric_res['commercial_holding_usd_yr']:,.0f}/yr)")
    print(f"Stock Reduction                        : {metric_res['stock_reduction_units']} units (${metric_res['annual_holding_savings_usd']:,.0f}/yr saved)")
    print(f"\nSaved full results -> {SIM_OUT}")
    return summary


if __name__ == "__main__":
    run_30day_fleet_simulation()
