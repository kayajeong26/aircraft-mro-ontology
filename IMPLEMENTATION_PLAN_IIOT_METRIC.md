# Aircraft MRO Ontology — IIoT, Edge AI & Commercial METRIC Implementation Plan

> **목적:** 한국항공대학교 정비관리 교수님(전 대한항공 정비본부장)의 현장 자문 피드백을 반영하고, 공고 핵심 갭(`IIoT`, `Advanced SQL`, `Edge AI`) 및 2024 NASA Student Launch `EOQ` 경험을 하나로 연결하여 GitHub 포트폴리오 및 캡스톤 프로토타입을 완성하기 위한 구현 설계서.

---

## 1. 핵심 아키텍처 (4-Layer End-to-End)

1. **Layer 0 · IIoT & Edge AI (`src/telemetry/` — 신규 구현)**
   - **데이터셋:** NASA C-MAPSS Turbofan Engine (`FD001` 1차 구축, 이후 `FD004` 확장 가능)
     - 26개 원천 컬럼: `unit_id`, `cycle`, `setting_1..3`, `s1..s21`
     - 참고 스키마 이미지: `data/extracted/fig5_cmapss_data_schema.png`
   - **Strict Train/Serving 분리 (Data Leakage 차단):**
     - `train_FD001.txt` (100대 Run-to-Failure) 내부에서 **`unit_id` 기준 `GroupSplit` (80 Train / 20 Val)**
     - `test_FD001.txt` + `RUL_FD001.txt`는 최종 오프라인 평가 전용
     - **Train-only Fit:** `VarianceThreshold` (FD001 상수 센서 7개: `s1, s5, s6, s10, s16, s18, s19` 제거) 및 `StandardScaler`는 오직 Train 80대로만 `fit`
     - **타겟 라벨링 (학습 전용):** `RUL_capped = min(RUL, 125)` (실시간 추론 단계에서는 절대 사용하지 않음)
     - **평가 지표:** `RMSE` + **NASA Asymmetric Score** (늦은 예측/AOG 미탐지에 더 큰 페널티)
   - **구현 모듈:**
     1. `src/telemetry/sql_feature_store.py` (**DuckDB Advanced SQL**): `CTEs` + `Window Functions` (`AVG/STDDEV OVER (PARTITION BY unit_id ORDER BY cycle ROWS BETWEEN 19 PRECEDING AND CURRENT ROW)`, `LAG(..., 5)`)로 롤링 통계 및 센서 드리프트 피처 추출.
     2. `src/telemetry/rul_anomaly_model.py` (**PyTorch 1D-CNN 또는 GRU**): `[30 cycles × 14 active sensors]` 슬라이딩 윈도우 기반 RUL 예측 + 잔차/에러 분석.
     3. `src/telemetry/edge_quantize_onnx.py` (**Edge AI 경량화 벤치마크**): PyTorch `FP32` → `ONNX` 변환 → `INT8 Dynamic Quantization` 적용 후 **모델 크기(MB), 추론 지연시간(ms), RMSE/NASA Score 비교표** 출력.
     4. `OnlineInferencePipeline`: 실시간 스트림 1사이클씩 유입 시 저장된 Scaler로 `transform` → ONNX INT8 추론 → `predicted_RUL <= L_eff` 시 MRO 온톨로지 에이전트 자동 트리거.

2. **Layer 1 · FAA Engineering Knowledge Graph (기존 자산)**
   - `data/extracted/turbine_ontology_pilot.json` (ATA 72 Turbine Engine → Component → FailureMode → MaintenanceTask / Tooling / 동반 소모품)
   - Engine sensor degradation(HPC/Fan)을 ATA 72 결함 노드에 매핑.

3. **Layer 2 · Commercial MRO Global Network Ontology (`src/scm/` 확장)**
   - 기존 `data/synthetic_scm/mro_supply_chain.json` + `data/extracted/scm_shadow_rules.json` 기반.
   - **내부 2계층:** `MainBase` (ICN), `RemoteStation` (FRA 등, `customs_delay_hours`, `handling_surcharge_usd`), `InHouseShop` (`in_house_engine_capability`, `shop_tat_hours`).
   - **외부 보충 채널 (Global Network):** `OEM_PBH`, `AirlinePool`, `USM_Broker`, `PMA_Vendor`, `ThirdPartyMRO`.
   - 참고 시각화: `data/extracted/fig3_layer2_to_step1_translation.png`

4. **Layer 3 · Ontology-Constrained Optimization (`src/agent/` 확장)**
   - 참고 시각화: `data/extracted/fig4_step1_to_step2b_metric.png`
   - **Step 1 (Ontology Constraint Solver):** 항공기 계약(`ownership`, `lessor_pma_approved`, `lessor_usm_approved`, `requires_dual_release`, `support_program`) 및 규제(8130-3) 필터링 후, 가능 경로별 **`(L_eff, C_eff, TAT)`** 반환.
   - **Step 2A (소모품 — RUL 기반 Dynamic `(Q, R)`):**
     - 2024 NASA Student Launch `EOQ` 대시보드 개념을 발전시켜, `Q = sqrt(2DS/H)` 및 RUL 예측 기반 동적 재주문점 $R_{dyn}$ 적용 (과잉 재고 없이 $\text{RUL} \le L_{eff}$ 시 선제 발주).
   - **Step 2B (고가 엔진 부품 Rotable — Commercial METRIC `(S-1, S)`):**
     - 실시간 AOG 최소비용 선택: $\min_p \big(C_{eff}(p) + b_{AOG} \cdot \max(0, L_{eff}(p) - \text{RTS})\big)$
     - Palm's Theorem 기반 창고별 목표 재고 $S^*$ 산출 ($E[\text{Pipeline}_i] = \lambda_i \cdot L_{eff, i}^*$): 사내 수리 TAT만 쓰는 고전 METRIC 대비 Global Network($L_{eff}^*$) 반영 시 외지 재고 축소 효과 시뮬레이션.

---

## 2. GitHub 공개용 정리 체크리스트

- [ ] `git init` 및 `.gitignore` 추가 (개인 커리어/해커톤 가이드 PDF: `2027_Manufacturing...pdf`, `Aerospace_Chicago...pdf`, `CoffeeChat_Synthesis...pdf`, `MS-ADS Capstone...`, `.env`, 대용량 `references/` 제외)
- [ ] `requirements.txt` 정리 (`duckdb`, `torch`, `onnx`, `onnxruntime`, `scikit-learn`, `pandas`, `numpy`, `matplotlib`, `python-dotenv`, `google-genai`)
- [ ] `src/telemetry/` 구현 및 `FD001` 실행 결과/ONNX 벤치마크 수치 확보
- [ ] `src/agent/`에 `Dynamic (Q, R)` + `Commercial METRIC` + 멀티 항공기 30일 시뮬레이션 연결
- [ ] `tests/` 스모크 테스트 추가 (SQL 피처, ONNX 추론, 온톨로지 필터, METRIC 비용 계산)
- [ ] `README.md` 영문/국문 포트폴리오 버전 작성 (`fig1`~`fig5` 이미지 및 벤치마크 표 포함)
