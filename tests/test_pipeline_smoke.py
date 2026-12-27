import json
import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src" / "telemetry"))
sys.path.insert(0, str(ROOT_DIR / "src" / "agent"))
sys.path.insert(0, str(ROOT_DIR / "ontology" / "tools"))

from edge_quantize_onnx import OnlineInferencePipeline  # noqa: E402
from metric_optimizer import (  # noqa: E402
    compute_commercial_metric_rotable,
    compute_dynamic_qr_consumable,
    solve_ontology_constraints,
)
from sql_feature_store import compute_sql_features, load_fd001_raw  # noqa: E402
from validate_dtdl import validate_models, validate_sample  # noqa: E402


class TestMROPipelineSmoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scm = json.loads((ROOT_DIR / "data" / "synthetic_scm" / "mro_supply_chain.json").read_text(encoding="utf-8"))
        _, cls.test_df, _ = load_fd001_raw()

    def test_duckdb_sql_features(self):
        buf = self.test_df[self.test_df["unit_id"] == 31].copy()
        feat_df = compute_sql_features(buf)
        self.assertIn("s2_roll20_mean", feat_df.columns)
        self.assertIn("s2_drift5", feat_df.columns)
        self.assertEqual(len(feat_df), len(buf))

    def test_onnx_int8_online_inference(self):
        pipe = OnlineInferencePipeline()
        buf = self.test_df[self.test_df["unit_id"] == 31].copy()
        res = pipe.predict_from_buffer(buf, l_eff_cycles=20.0)
        self.assertIn("predicted_rul_cycles", res)
        self.assertTrue(0.0 <= res["predicted_rul_cycles"] <= 125.0)
        self.assertTrue(res["trigger_mro_agent"])

    def test_ontology_constraint_solver_filters_pma_and_coc(self):
        sol = solve_ontology_constraints(self.scm, tail_number="HL8022", component_id="turbine_blade")
        self.assertIsNotNone(sol["optimal_path"])
        self.assertEqual(sol["optimal_path"]["pn"], "PN-HPTB-7251-USM")
        self.assertGreaterEqual(len(sol["rejected_paths"]), 3)

    def test_dynamic_qr_and_commercial_metric(self):
        qr = compute_dynamic_qr_consumable(120, 150, 120, predicted_rul_cycles=10.0, lead_time_cycles=16.0)
        self.assertTrue(qr["preemptive_order_triggered"])
        self.assertGreater(qr["eoq_q_star"], 0)

        met = compute_commercial_metric_rotable(36.0, 28.0, 2.0, 5040.0)
        self.assertLess(met["commercial_s_star"], met["classical_s_star"])
        self.assertGreater(met["annual_holding_savings_usd"], 0)

    def test_dtdl_ontology_schema_and_sample_graph(self):
        interfaces = validate_models()
        self.assertEqual(len(interfaces), 6)
        self.assertIn("dtmi:aero:mro:RotableComponent;1", interfaces)
        twin_count = validate_sample(interfaces)
        self.assertEqual(twin_count, 5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
