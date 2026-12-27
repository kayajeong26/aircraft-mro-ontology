# Aircraft MRO Operational Ontology & Edge AI Supply Chain Agent

An end-to-end **4-Layer Industrial AI & Supply Chain Optimization** prototype for commercial aviation Maintenance, Repair, and Overhaul (MRO). Combines **Edge RUL Diagnostics (NASA C-MAPSS + DuckDB SQL + ONNX INT8)** with an **FAA Engineering Knowledge Graph**, **Commercial MRO Global Network Constraints**, and **Dynamic `(Q, R)` / Commercial METRIC `(S-1, S)`** optimization.

---

## 1. Architecture Overview (4-Layer End-to-End)

```text
[Layer 0: IIoT & Edge AI]  NASA C-MAPSS FD001 -> DuckDB Window SQL -> 1D-CNN -> ONNX INT8
                                  │  (Triggers when predicted_RUL <= L_eff)
                                  ▼
[Layer 1: Engineering KG]  FAA-H-8083-32B (Turbine Hot Section) -> Component/Failure/Task/Tooling
                                  │
                                  ▼
[Layer 2: Global MRO SCM]  Main Base vs Remote Station · In-House Shop · 8130-3 · Lessor PMA/USM
                                  │
                                  ▼
[Layer 3: Optimization]    Ontology Solver -> Dynamic (Q, R) Consumables & Commercial METRIC (S-1, S)
```

---

## 2. Verified Benchmark & Simulation Results

### A. Edge AI Quantization Benchmark (`NASA C-MAPSS FD001`, 100 Test Engines)
| Runtime | Model Size (MB) | Avg Latency (ms) | Test RMSE (Capped 125) | NASA Asymmetric Score |
| :--- | :---: | :---: | :---: | :---: |
| **PyTorch FP32** | `0.8371` | `4.0772` | `14.207` | `366.61` |
| **ONNX FP32** | `0.8294` | `0.7848` | `14.207` | `366.61` |
| **ONNX INT8 (Dynamic Quant)** | **`0.2167`** *(-74.1%)* | `1.3534` *(3.0x faster)* | `14.262` | **`365.27`** |

### B. 30-Day Multi-Aircraft E2E Simulation (`FD001` 10 Engines across Main Base & Remote)
- **Pre-emptive RUL Catches (`<= 20 cycles`):** `7 / 10` engines caught before failure
- **Total AOG Downtime:** `438.0 h` (Reactive Baseline) → **`24.0 h`** (Proposed)
- **Total Operating & Procurement Cost:** `$6,422,000` → **`$555,500`** (**91.4% cost reduction**)

### C. Commercial METRIC `(S-1, S)` Stock Optimization (120 Engines/yr, 30% Unscheduled)
- **Classical METRIC** (In-House Shop TAT = 28 days): Target Stock $S^* = 6$ units (`$30,240/yr` holding)
- **Commercial METRIC** (Global Pool $L_{\text{eff}}^* = 2$ days): Target Stock **$S^* = 1$ unit** (`$5,040/yr` holding)
- **Net Inventory Reduction:** **`5` spare units (`$25,200/yr` saved per SKU)**

---

## 3. Repository Structure

```text
aircraft-mro-ontology/
├── .github/workflows/              # CI: DTDL schema validation + pipeline smoke tests
├── ontology/                       # Microsoft Azure Open Digital Twins (DTDL v3) standard schemas
│   ├── model/                      # Modular DTDL JSON-LD interfaces (dtmi:aero:mro:*;1)
│   ├── samples/                    # Sample Digital Twin instance graph (HL8022)
│   └── tools/validate_dtdl.py      # DTDL JSON-LD & reference integrity validator
├── data/
│   ├── cmapss/                     # NASA C-MAPSS FD001 dataset
│   ├── extracted/                  # FAA turbine ontology, shadow rules, benchmarks, simulation JSON
│   └── synthetic_scm/              # Layer 2 Commercial MRO Global Network dataset
├── models/                         # Saved PyTorch FP32, ONNX FP32/INT8, and Train-fitted scaler
├── src/
│   ├── telemetry/
│   │   ├── sql_feature_store.py    # DuckDB CTEs + Window Functions (GroupSplit, Train-only fit)
│   │   ├── rul_anomaly_model.py    # PyTorch 1D-CNN RUL predictor
│   │   └── edge_quantize_onnx.py   # ONNX INT8 quantization benchmark & OnlineInferencePipeline
│   ├── ingest/                     # FAA PDF extraction & MRO tacit shadow-rule ingestion
│   ├── scm/build_synthetic_scm.py  # Layer 2 Global MRO Network generator
│   └── agent/
│       ├── metric_optimizer.py     # Ontology Constraint Solver, Dynamic (Q,R), Commercial METRIC
│       ├── end_to_end_sim.py       # 30-day multi-aircraft E2E simulation
│       └── mro_supply_agent.py     # CLI decision brief + Gemini action summary
├── tests/test_pipeline_smoke.py    # End-to-end smoke tests
├── app.py                          # Streamlit interactive dashboard
└── MRO_Dashboard_Demo.html         # Standalone browser demo
```

---

## 4. Quickstart

```bash
pip install -r requirements.txt

# 0. Validate DTDL v3 ontology schemas & sample twin graph
python ontology/tools/validate_dtdl.py

# 1. Layer 0: DuckDB SQL features -> 1D-CNN training -> ONNX INT8 benchmark
python src/telemetry/sql_feature_store.py
python src/telemetry/rul_anomaly_model.py
python src/telemetry/edge_quantize_onnx.py

# 2. Layer 2 & 3: 30-Day E2E Simulation & Commercial METRIC
python src/scm/build_synthetic_scm.py
python src/agent/end_to_end_sim.py

# 3. Smoke Tests
python tests/test_pipeline_smoke.py
```
