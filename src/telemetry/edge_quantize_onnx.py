import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
import pandas as pd
import torch
from onnxruntime.quantization import QuantType, quantize_dynamic

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "telemetry"))

from rul_anomaly_model import TurbofanRULCNN, compute_nasa_score, compute_rmse  # noqa: E402
from sql_feature_store import (  # noqa: E402
    build_last_windows_for_test,
    compute_sql_features,
    prepare_fd001_datasets,
)

MODEL_DIR = ROOT_DIR / "models"
BENCHMARK_OUT = ROOT_DIR / "data" / "extracted" / "onnx_benchmark_results.json"


def export_and_quantize():
    pt_path = MODEL_DIR / "rul_cnn_fp32.pt"
    fp32_onnx = MODEL_DIR / "rul_cnn_fp32.onnx"
    int8_onnx = MODEL_DIR / "rul_cnn_int8.onnx"

    ckpt = torch.load(pt_path, map_location="cpu", weights_only=True)
    in_features = ckpt["in_features"]
    window_size = ckpt["window_size"]

    model = TurbofanRULCNN(in_features=in_features)
    model.load_state_dict(ckpt["state_dict"])
    model.eval()

    dummy = torch.randn(1, window_size, in_features, dtype=torch.float32)
    torch.onnx.export(
        model,
        dummy,
        str(fp32_onnx),
        input_names=["telemetry_window"],
        output_names=["predicted_rul"],
        dynamic_axes={"telemetry_window": {0: "batch_size"}, "predicted_rul": {0: "batch_size"}},
        opset_version=17,
        dynamo=False,
    )

    quantize_dynamic(
        model_input=str(fp32_onnx),
        model_output=str(int8_onnx),
        weight_type=QuantType.QInt8,
    )
    return model, pt_path, fp32_onnx, int8_onnx


def benchmark_latency_ms(fn, sample: np.ndarray, warmup: int = 20, runs: int = 400) -> float:
    for _ in range(warmup):
        fn(sample)
    t0 = time.perf_counter()
    for _ in range(runs):
        fn(sample)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return elapsed_ms / runs


def run_benchmark():
    model, pt_path, fp32_onnx, int8_onnx = export_and_quantize()
    ds = prepare_fd001_datasets(window_size=30, rul_cap=125, random_state=42)
    X_test, y_test = ds["X_test"], ds["y_test"]
    single_sample = X_test[:1]

    # 1. PyTorch FP32
    with torch.no_grad():
        pt_preds = np.clip(model(torch.from_numpy(X_test)).numpy(), 0, 125)
        pt_lat = benchmark_latency_ms(
            lambda x: model(torch.from_numpy(x)).numpy(), single_sample
        )

    # 2. ONNX FP32
    sess_fp32 = ort.InferenceSession(str(fp32_onnx), providers=["CPUExecutionProvider"])
    fp32_preds = np.clip(sess_fp32.run(None, {"telemetry_window": X_test})[0], 0, 125)
    fp32_lat = benchmark_latency_ms(
        lambda x: sess_fp32.run(None, {"telemetry_window": x}), single_sample
    )

    # 3. ONNX INT8
    sess_int8 = ort.InferenceSession(str(int8_onnx), providers=["CPUExecutionProvider"])
    int8_preds = np.clip(sess_int8.run(None, {"telemetry_window": X_test})[0], 0, 125)
    int8_lat = benchmark_latency_ms(
        lambda x: sess_int8.run(None, {"telemetry_window": x}), single_sample
    )

    results = [
        {
            "runtime": "PyTorch FP32",
            "model_size_mb": round(pt_path.stat().st_size / (1024 * 1024), 4),
            "avg_latency_ms": round(pt_lat, 4),
            "test_rmse": round(compute_rmse(y_test, pt_preds), 3),
            "test_nasa_score": round(compute_nasa_score(y_test, pt_preds), 2),
        },
        {
            "runtime": "ONNX FP32",
            "model_size_mb": round(fp32_onnx.stat().st_size / (1024 * 1024), 4),
            "avg_latency_ms": round(fp32_lat, 4),
            "test_rmse": round(compute_rmse(y_test, fp32_preds), 3),
            "test_nasa_score": round(compute_nasa_score(y_test, fp32_preds), 2),
        },
        {
            "runtime": "ONNX INT8 (Dynamic Quant)",
            "model_size_mb": round(int8_onnx.stat().st_size / (1024 * 1024), 4),
            "avg_latency_ms": round(int8_lat, 4),
            "test_rmse": round(compute_rmse(y_test, int8_preds), 3),
            "test_nasa_score": round(compute_nasa_score(y_test, int8_preds), 2),
        },
    ]

    BENCHMARK_OUT.parent.mkdir(parents=True, exist_ok=True)
    BENCHMARK_OUT.write_text(json.dumps(results, indent=2), encoding="utf-8")

    print("\n=== Edge AI Benchmark (PyTorch FP32 vs ONNX FP32 vs ONNX INT8) ===")
    print(f"{'Runtime':<28} | {'Size (MB)':>9} | {'Latency (ms)':>12} | {'RMSE':>7} | {'NASA Score':>10}")
    print("-" * 78)
    for r in results:
        print(
            f"{r['runtime']:<28} | {r['model_size_mb']:>9.4f} | {r['avg_latency_ms']:>12.4f} | "
            f"{r['test_rmse']:>7.3f} | {r['test_nasa_score']:>10.2f}"
        )
    print(f"\nSaved benchmark -> {BENCHMARK_OUT}")


class OnlineInferencePipeline:
    """
    Streaming inference pipeline for on-wing / edge diagnostics.
    Uses ONLY saved Train-fitted scaler + ONNX INT8 model (no ground-truth RUL labels).
    """

    def __init__(
        self,
        onnx_path: Path = MODEL_DIR / "rul_cnn_int8.onnx",
        scaler_path: Path = MODEL_DIR / "feature_scaler.pkl",
    ):
        with open(scaler_path, "rb") as f:
            bundle = pickle.load(f)
        self.scaler = bundle["scaler"]
        self.active_sensors = bundle["active_sensors"]
        self.feature_cols = bundle["feature_cols"]
        self.window_size = bundle["window_size"]
        self.session = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])

    def predict_from_buffer(self, telemetry_df: pd.DataFrame, l_eff_cycles: float = 20.0) -> dict:
        feat_df = compute_sql_features(telemetry_df, self.active_sensors)
        feat_df[self.feature_cols] = self.scaler.transform(feat_df[self.feature_cols])
        windows, unit_ids = build_last_windows_for_test(feat_df, self.feature_cols, self.window_size)
        preds = np.clip(self.session.run(None, {"telemetry_window": windows})[0], 0, 125)

        outputs = []
        for uid, pred in zip(unit_ids, preds):
            rul_val = float(round(float(pred), 2))
            outputs.append({
                "unit_id": int(uid),
                "predicted_rul_cycles": rul_val,
                "l_eff_threshold_cycles": l_eff_cycles,
                "trigger_mro_agent": rul_val <= l_eff_cycles,
            })
        return outputs[0] if len(outputs) == 1 else {"units": outputs}


if __name__ == "__main__":
    run_benchmark()
