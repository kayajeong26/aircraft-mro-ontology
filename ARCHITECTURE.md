# 항공기 MRO & 공급망 운영 온톨로지 아키텍처 (Architecture)

## 1. 프로젝트 목표 및 핵심 문제 (Problem Statement)

### 해결하려는 현업 문제
항공기 정비 현장에서 정기 점검은 사전 예측과 부품 준비가 가능하지만, 점검 중 돌발적으로 발견되는 **비계획 정비(Unscheduled Maintenance / Non-Routine Card, NRC)**는 심각한 병목을 유발합니다.
* **단절된 정보 흐름:** 정비 교범/매뉴얼(PDF)의 기술 지식 ↔ 창고 재고 및 대체품 정보(ERP) ↔ 공급사 리드타임(SCM)이 서로 분리되어 있어, 결함 발생 시 엔지니어와 자재 플래너가 수작업으로 대조해야 합니다.
* **결과:** 부품 1개 조달 지연으로 항공기가 행거에 묶여 **정비 소요일수(TAT) 지연** 및 **운항 중단 손실(AOG Cost)**이 발생합니다.

### 프로젝트 목표
> **공개 FAA 정비 교범(PDF)을 LLM으로 구조화한 엔지니어링 지식 그래프에, 공급망 운영 데이터(재고·대체품·리드타임)와 AI 에이전트를 결합하여 "결함 진단 → 동반 부품 파악 → 최적 발주/대응 액션"을 자동 제안하는 운영 온톨로지(Operational Ontology) 프로토타입 구축**

---

## 2. 3계층 시스템 아키텍처 (3-Layer Architecture)

```text
[Layer 3: AI 에이전트 & 의사결정 액션 계층]
  └─ 결함 입력 → 온톨로지 다중 홉 탐색 → 재고/리드타임 비교 → 발주·대응안(Action) 제안
        ▲
        │ (그래프 쿼리 & 시뮬레이션)
        ▼
[Layer 2: 공급망·운영 데이터 계층 (Synthetic ERP/MRO)]
  └─ 가상 P/N ↔ 대체품(Alternate) ↔ 창고 재고 ↔ 공급사 리드타임/비용 ↔ 작업지시서(WorkOrder)
        ▲
        │ (부품 유형 - 실제 P/N 매핑)
        ▼
[Layer 1: 엔지니어링 지식 계층 (FAA 교범 PDF → LLM 추출)]
  └─ 계통(ATA System) → 부품(Component) → 고장유형(FailureMode) → 점검/정비(Task) → 동반부품/공구
```

### Layer 1. 엔지니어링 지식 계층 (Engineering Knowledge Graph)
* **데이터 출처:** 100% 공개 및 저작권 제한이 없는 **FAA 정비 교범** (예: *FAA-H-8083-32B Aviation Maintenance Technician Handbook – Powerplant*, Turbine 챕터 등)
* **구축 방식:**
  1. 문서 구조(장/절/항)를 보존하는 PDF 파싱
  2. LLM을 이용한 개체(Node) 및 관계(Edge) 추출 + 원문 페이지/문단 출처(Citation) 태깅
* **역할:** *"특정 결함이나 작업 시 어떤 계통의 어떤 부품들을 함께 점검·교체해야 하는가?"*에 대한 엔지니어링 근거 제공

### Layer 2. 공급망·운영 데이터 계층 (Supply Chain & Operations Layer)
* **데이터 출처:** 실제 항공사 대외비(AMM/IPC, SAP 재고)를 대체하는 **현실 기반 합성 데이터(Synthetic Data)**
* **구축 방식:** Layer 1의 부품 개념(예: `Turbine Blade`, `Fuel Nozzle`, `Seal`)에 구체적인 부품 번호(`P/N`), 대체 가능 부품(`Alternate/PMA`), 창고별 재고량, 공급사별 리드타임·단가·긴급(AOG) 배송비를 매핑
* **역할:** *"필요한 부품이 지금 어디에 몇 개 있고, 없으면 대체품이나 긴급 발주로 며칠 안에 구할 수 있는가?"* 계산

### Layer 3. AI 에이전트 & 의사결정 액션 계층 (Agentic Decision & Action)
* **동작 흐름:**
  1. **결함 접수:** 현장 리포트 입력 (예: *"터빈 구역 과온도(Overtemp) 및 블레이드 손상 의심"*)
  2. **그래프 탐색:** Layer 1 온톨로지를 타고 필수 점검 부품, 동반 교체 소모품(Gasket/Seal 등), 필요 특수공구 도출
  3. **공급망 시뮬레이션:** Layer 2에서 창고 재고 확인 → 부족 시 대체품(Alternate P/N) 탐색 → 공급사별 리드타임과 AOG 지연 비용 비교
  4. **액션 제안 (Human-in-the-Loop):** 최종 발주 추천서, 창고 간 재고 이동안, 근거 매뉴얼 출처를 함께 출력

---

## 3. 핵심 온톨로지 스키마 초안 (Core Ontology Schema)

### 주요 노드 (Entities)
| 계층 | 노드명 | 설명 | 예시 |
| :--- | :--- | :--- | :--- |
| **Layer 1** | `System` | 항공기 계통 (ATA Chapter 기준) | ATA 72 Turbine Engine |
| **Layer 1** | `Component` | 계통 내 물리적 부품 유형 | High-Pressure Turbine Blade, Seal |
| **Layer 1** | `FailureMode` | 고장 유형 및 결함 증상 | Overtemperature, Creep, FOD, Crack |
| **Layer 1** | `MaintenanceTask` | 점검, 탈거, 수리, 교체 절차 | Hot Section Inspection, Borescope |
| **Layer 1** | `Tooling` | 작업에 필요한 특수공구/장비 | Borescope, Torque Wrench |
| **Layer 2** | `PartNumber` | 실제 발주·관리 단위 부품 번호 | PN-TB-7201 (OEM), PN-TB-7201-PMA |
| **Layer 2** | `Warehouse` | 부품 보관 창고 및 위치 | ICN Hangar Store, Gimpo Hub |
| **Layer 2** | `Supplier` | 부품 공급업체 및 리드타임/단가 | Vendor A (14일), Vendor B (AOG 2일) |

### 주요 관계 (Relationships)
* `(System)-[:HAS_COMPONENT]->(Component)`
* `(Component)-[:EXHIBITS_FAILURE]->(FailureMode)`
* `(FailureMode)-[:REQUIRES_TASK]->(MaintenanceTask)`
* `(MaintenanceTask)-[:REQUIRES_PART]->(Component)` *(동반 교체 소모품 포함)*
* `(MaintenanceTask)-[:REQUIRES_TOOL]->(Tooling)`
* `(Component)-[:MAPPED_TO_PN]->(PartNumber)`
* `(PartNumber)-[:INTERCHANGEABLE_WITH]->(PartNumber)` *(대체 가능 부품)*
* `(PartNumber)-[:STORED_IN {qty}]->(Warehouse)`
* `(Supplier)-[:SUPPLIES {lead_time_days, unit_cost, aog_cost}]->(PartNumber)`

---

## 4. 기술 스택 및 단계별 로드맵

* **Phase 1: 파일럿 구축 (현재 — `AI Agent in Supply Chain`)**
  * FAA Powerplant 교범 **터빈(Turbine) 챕터** PDF 파싱 및 LLM 온톨로지 추출 테스트
  * Python + 그래프 DB(Neo4j 또는 경량 NetworkX 프로토타입) 적재
  * 가상 공급망 데이터 결합 및 발주/대응 AI 에이전트 CLI/대시보드 구현
* **Phase 2: 현장 검증 및 보완 (Deployment Strategist 실습)**
  * 항공대 교수님(전 대한항공 정비본부장 등) 및 MRO 현업 동문 인터뷰
  * 인터뷰에서 도출된 실제 병목(예: 대체품 승인 규정, AOG 판단 기준, 특수공구 공유 이슈)을 온톨로지 규칙에 반영
* **Phase 3: 운영 및 배포 고도화 (3월 말 — `MLOps`)**
  * PDF 추출 및 그래프 업데이트 파이프라인 자동화
  * 에이전트 추론 품질 평가셋(Ground-Truth) 구축, 컨테이너(Docker) 패키징 및 모니터링

---

## 5. 디렉터리 구조 계획

```text
aircraft-mro-ontology/
├── ARCHITECTURE.md          # 전체 아키텍처 및 로드맵 (현재 문서)
├── README.md                # 프로젝트 개요
├── data/
│   ├── raw_pdfs/            # FAA 공개 교범 PDF (예: Turbine 챕터)
│   ├── extracted/           # LLM이 추출한 JSON 그래프 데이터
│   └── synthetic_scm/       # 가상 P/N, 재고, 공급사 데이터
├── src/
│   ├── ingest/              # PDF 파싱 및 LLM 온톨로지 추출 스크립트
│   ├── graph/               # 그래프 적재 및 탐색 쿼리
│   └── agent/               # 공급망 의사결정 AI 에이전트
└── notebooks/               # 실험 및 시각화
```
