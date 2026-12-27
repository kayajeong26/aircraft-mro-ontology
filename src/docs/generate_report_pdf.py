from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parents[2]
OUT_HTML = ROOT_DIR / "data" / "extracted" / "build_report.html"
OUT_PDF = ROOT_DIR / "Aircraft_MRO_Ontology_Build_Report.pdf"

HTML_CONTENT = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<title>항공기 MRO 운영 온톨로지 프로젝트 구축 보고서</title>
<style>
  @page {
    size: A4;
    margin: 18mm 16mm 18mm 16mm;
  }
  body {
    font-family: "Malgun Gothic", "Apple SD Gothic Neo", sans-serif;
    color: #1e293b;
    line-height: 1.62;
    font-size: 10.5pt;
    margin: 0;
  }
  .cover {
    border-bottom: 3px solid #0f172a;
    padding-bottom: 14px;
    margin-bottom: 22px;
  }
  .cover .badge {
    display: inline-block;
    background: #0f172a;
    color: #f8fafc;
    font-size: 8.5pt;
    font-weight: 700;
    padding: 3px 9px;
    border-radius: 4px;
    letter-spacing: 0.5px;
    margin-bottom: 8px;
  }
  h1 {
    font-size: 20pt;
    margin: 4px 0 6px 0;
    color: #0f172a;
  }
  .subtitle {
    color: #475569;
    font-size: 10.5pt;
    margin: 0;
  }
  .meta-grid {
    display: table;
    width: 100%;
    margin-top: 12px;
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 9.2pt;
  }
  h2 {
    font-size: 13.5pt;
    color: #0f172a;
    border-left: 4px solid #2563eb;
    padding-left: 10px;
    margin-top: 24px;
    margin-bottom: 10px;
    page-break-after: avoid;
  }
  h3 {
    font-size: 11pt;
    color: #1e40af;
    margin-top: 14px;
    margin-bottom: 6px;
    page-break-after: avoid;
  }
  p { margin: 6px 0 10px 0; }
  ul, ol { margin: 6px 0 12px 0; padding-left: 20px; }
  li { margin-bottom: 4px; }
  code {
    font-family: Consolas, "Courier New", monospace;
    background: #f1f5f9;
    color: #0f172a;
    padding: 1px 5px;
    border-radius: 3px;
    font-size: 9pt;
  }
  pre {
    background: #0f172a;
    color: #e2e8f0;
    padding: 10px 12px;
    border-radius: 6px;
    font-family: Consolas, "Courier New", monospace;
    font-size: 8.5pt;
    line-height: 1.45;
    white-space: pre-wrap;
    page-break-inside: avoid;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0 14px 0;
    font-size: 9pt;
    page-break-inside: avoid;
  }
  th, td {
    border: 1px solid #cbd5e1;
    padding: 6px 8px;
    text-align: left;
    vertical-align: top;
  }
  th {
    background: #f1f5f9;
    font-weight: 700;
    color: #0f172a;
  }
  .callout {
    background: #eff6ff;
    border-left: 4px solid #2563eb;
    padding: 10px 12px;
    border-radius: 0 6px 6px 0;
    margin: 10px 0 14px 0;
    font-size: 9.8pt;
    page-break-inside: avoid;
  }
  .warn {
    background: #fef2f2;
    border-left: 4px solid #dc2626;
    padding: 10px 12px;
    border-radius: 0 6px 6px 0;
    margin: 10px 0 14px 0;
    font-size: 9.8pt;
    page-break-inside: avoid;
  }
  .step-tag {
    display: inline-block;
    background: #dbeafe;
    color: #1e40af;
    font-weight: 700;
    font-size: 8.5pt;
    padding: 2px 7px;
    border-radius: 4px;
    margin-right: 6px;
  }
  .page-break { page-break-before: always; }
</style>
</head>
<body>

<div class="cover">
  <div class="badge">PROJECT BUILD REPORT · AIRCRAFT MRO ONTOLOGY</div>
  <h1>항공기 MRO 운영 온톨로지 및 공급망 AI 에이전트 구축 보고서</h1>
  <p class="subtitle">문제 정의부터 FAA 교범 파싱, 현장 암묵지(Shadow Rules) 수집, 가상 공급망 및 의사결정 대시보드까지 — 제작 순서 그대로 정리한 상세 기록</p>
  <div class="meta-grid">
    <strong>작업 폴더:</strong> <code>aircraft-mro-ontology/</code> &nbsp;|&nbsp;
    <strong>핵심 기술:</strong> Python 3.12, pypdf, Gemini (<code>gemini-3.5-flash-lite</code>), Playwright, Streamlit &nbsp;|&nbsp;
    <strong>작성일:</strong> 2026-12-16
  </div>
</div>

<div class="callout">
  <strong>한눈에 보는 이 프로젝트의 핵심:</strong><br>
  기존 항공 AI 프로젝트들은 "매뉴얼 Q&amp;A 챗봇"이나 "정비 개념 설계도"에서 멈추는 경우가 많습니다. 본 프로젝트는 <strong>(1) 공개 FAA 정비 교범 PDF에서 뽑은 엔지니어링 지식 그래프(Layer 1)</strong> 위에, <strong>(2) 실제 현장 정비사·자재팀의 암묵지를 반영한 공급망 데이터(Layer 2)</strong>를 얹고, <strong>(3) 결함 발생 시 동반 부품·인증 서류·리스사 계약·AOG 비용까지 따져 발주 액션을 제안하는 AI 에이전트(Layer 3)</strong>까지 하나로 연결한 프로토타입입니다.
</div>

<h2><span class="step-tag">STEP 1</span> 프로젝트 시작 및 문제 정의 · 레퍼런스 조사</h2>
<p>처음에는 막연한 아이디어("FAA 정비 규범 PDF를 LLM으로 읽어 디지털 트윈화하고 부품 주문과 연결")에서 출발했습니다. 이를 실제 항공 산업과 공급망 관리(SCM)에서 가장 아파하는 문제로 구체화하기 위해 기존 깃허브 레퍼런스를 조사했습니다.</p>

<h3>1-1. 해결하려는 핵심 현업 문제</h3>
<ul>
  <li>정기 점검(A/C/D-Check)은 예측 가능하지만, 점검 중 돌발적으로 발견되는 <strong>비정규 결함(NRC, Non-Routine Card)</strong>은 정비 매뉴얼(PDF)–부품 호환성–공급망 리드타임이 단절되어 항공기가 행거에 묶이는 <strong>AOG(Aircraft on Ground)</strong>와 <strong>정비 소요일수(TAT) 지연</strong>을 유발합니다.</li>
</ul>

<h3>1-2. 깃허브 레퍼런스 조사 및 차별점 도출</h3>
<table>
  <thead>
    <tr><th>그룹</th><th>대표 레포지토리</th><th>한 일</th><th>빠진 부분 (우리의 차별점)</th></tr>
  </thead>
  <tbody>
    <tr><td>1. 예측/플래너</td><td><code>xdmanflow/Aerolisa</code></td><td>항공 온톨로지 기반 RUL 예측 및 정비 계획</td><td>정비 매뉴얼 절차 및 자재 발주 연동 부재</td></tr>
    <tr><td>2. 매뉴얼 Q&amp;A</td><td><code>palakpwl07/AeroOps</code>, <code>tanishq-byte/...</code>, <code>pimlphm/O-M-Flow</code></td><td>FAA/NASA 문서 기반 GraphRAG 및 고장 진단 Q&amp;A</td><td>진단/대답에서 끝나고 재고·대체품·발주로 이어지지 않음</td></tr>
    <tr><td>3. 정통 온톨로지</td><td><code>AMPO</code>, <code>kbss-cvut</code>, <code>rodaw92/Aerospace-Ontology</code></td><td>정비 프로세스 OWL 스키마 및 Neo4j 변환</td><td>LLM 문서 자동 추출 및 AI 에이전트 의사결정 부재</td></tr>
    <tr><td>4. 일반 공급망</td><td><code>neo4j-product-examples/ds-supply-chain</code></td><td>물류·공급사 병목 그래프 분석</td><td>항공 특유의 인증(8130-3), 대체품(PMA/USM) 규칙 부재</td></tr>
  </tbody>
</table>
<p>이 분석을 바탕으로 3계층(Layer 1 엔지니어링 지식 → Layer 2 공급망 운영 → Layer 3 AI 에이전트 액션) 설계도를 작성해 <code>ARCHITECTURE.md</code>와 <code>README.md</code>에 확정했습니다.</p>

<h2><span class="step-tag">STEP 2</span> FAA 공식 정비 교범 다운로드 및 터빈 구간 파싱</h2>
<p>실제 항공사 매뉴얼(AMM/IPC)은 저작권·대외비로 공개할 수 없으므로, 100% 공개 자료인 <strong>FAA 항공정비사 핸드북(Powerplant)</strong>을 사용했습니다. 전체 500페이지를 한 번에 처리하는 대신, 파일럿으로 가장 가치가 높은 <strong>터빈 엔진(Turbine) 구간</strong>만 추출했습니다.</p>

<ol>
  <li><strong>공식 PDF 수집 (<code>src/ingest/fetch_faa.py</code>):</strong> FAA 공식 핸드북 인덱스 페이지에서 <code>amt_powerplant_handbook.pdf</code>(FAA-H-8083-32B, 총 500페이지, 약 214.6MB) 주소를 찾아 <code>data/raw_pdfs/</code>에 저장했습니다.</li>
  <li><strong>목차 탐색 및 터빈 구간 추출 (<code>src/ingest/extract_turbine_text.py</code>):</strong> <code>pypdf</code>로 PDF 북마크를 읽어 터빈 관련 2개 핵심 구간 총 92페이지를 페이지 번호와 함께 <code>data/extracted/turbine_sections.json</code>으로 추출했습니다.
    <ul>
      <li><code>ch1_gas_turbine</code> (p.57~82, 26페이지, 81,277자): 가스터빈 구조, 압축기, 연소실, 터빈, 배기, 베어링·씰</li>
      <li><code>ch10_turbine_maintenance</code> (p.368~433, 66페이지, 243,833자): 연소실·연료노즐·터빈 디스크·블레이드 검사 및 교체 절차, 간극, 트러블슈팅</li>
    </ul>
  </li>
</ol>

<h2><span class="step-tag">STEP 3</span> Gemini를 이용한 Layer 1 엔지니어링 온톨로지 추출</h2>
<p>줄글 텍스트를 컴퓨터가 탐색할 수 있는 <strong>Key-Value 개체(Node)와 관계선(Edge)</strong>으로 바꾸기 위해, 10장 중 가장 핵심인 <strong>연소실·터빈 디스크·블레이드 검사 및 교체 8페이지(<code>p.415~422</code>, 22,282자)</strong>를 파일럿으로 선정해 <code>src/ingest/extract_ontology_gemini.py</code>를 실행했습니다.</p>

<ul>
  <li><strong>사용 모델:</strong> <code>gemini-3.5-flash-lite</code> (JSON Structured Output, <code>temperature=0.1</code>)</li>
  <li><strong>추출 결과 (<code>data/extracted/turbine_ontology_pilot.json</code>):</strong> <strong>총 20개 노드</strong>와 <strong>12개 관계선</strong> 추출 (모든 관계선에 원문 페이지 근거 Citation 포함)</li>
</ul>
<table>
  <thead>
    <tr><th>노드 유형</th><th>개수</th><th>추출된 주요 개념 예시</th></tr>
  </thead>
  <tbody>
    <tr><td><code>Component</code></td><td>7</td><td>Turbine Blade, Turbine Disc, Combustion Chamber Liner, Fuel Nozzle, Fir-Tree Serrations, Outer Shroud, Nozzle Inlet Guide Vane</td></tr>
    <tr><td><code>System</code></td><td>1</td><td>Exhaust Section (배기 구역)</td></tr>
    <tr><td><code>FailureMode</code></td><td>4</td><td>Stress Rupture Cracks (응력 파괴 균열), Fretting, Buckling, Tip Curling</td></tr>
    <tr><td><code>MaintenanceTask</code></td><td>4</td><td>Hot Section Inspection, Fluorescent Penetrant Inspection, Blending Repair, Moment-Weight Balancing</td></tr>
    <tr><td><code>Tooling</code></td><td>3</td><td>Magnifier and Light, Micrometer, Layout Dye and Felt Tip Marker</td></tr>
    <tr><td><code>InspectionCriteria</code></td><td>1</td><td>Nick Depth Criteria (0.008인치 초과 찍힘 거절 등)</td></tr>
  </tbody>
</table>

<div class="page-break"></div>

<h2><span class="step-tag">STEP 4</span> 현장 공급망 암묵지(Shadow Rules) 수집 및 규칙화</h2>
<p>가상 공급망 데이터를 책상머리 상상으로 만들면 현업성이 떨어지기 때문에, 실제 MRO 현장 정비사와 자재팀이 겪는 병목(암묵지)을 먼저 수집해 규칙화했습니다.</p>

<ol>
  <li><strong>산업 아티클 스크래핑 (<code>src/ingest/scrape_tacit_scm.py</code>):</strong> GA Telesis, Cap Logistics, APAS1 등 항공 MRO 공급망 전문 아티클 3편(총 약 4.1만 자)을 수집해 <code>data/tacit_raw/</code>에 저장했습니다.</li>
  <li><strong>Reddit 정비사 커뮤니티 수집 (<code>search_web_index</code> 방식):</strong> <code>r/aviationmaintenance</code> 및 <code>r/AircraftMechanics</code> 직접 크롤링은 Reddit 네트워크 보안 차단에 막혀, <code>job-simulator</code> 프로젝트에서 검증된 방식인 검색 색인 기반 수집(<code>search_web_index</code>)으로 현장 정비사 스레드 핵심 내용을 <code>data/tacit_raw/reddit_mro_search_index.md</code>에 정리했습니다.</li>
  <li><strong>4대 현장 암묵지 규칙 추출 (<code>src/ingest/extract_shadow_rules.py</code> → <code>data/extracted/scm_shadow_rules.json</code>):</strong>
    <ul>
      <li><strong>규칙 1 — 특수 씰런트 경화 시간 및 유통기한 병목:</strong> 항공용 특수 씰런트는 유통기한 관리가 엄격하고, 도포 후 <strong>최소 8~12시간 경화 대기(Cure Time)</strong>가 필요해 비행기 출고(RTS) 마감과 직접 충돌함.</li>
      <li><strong>규칙 2 — 브로커 실물 미보유 및 8130-3 서류 반려:</strong> PartsBase/ILS 브로커는 실물 재고 없이 중개하는 경우가 많고, 단순 제조사 확인서(CoC)만 보내고 정식 <strong><code>FAA 8130-3 / EASA Form 1</code> 이중 승인</strong>이 빠지면 입고 검수에서 즉시 반려됨.</li>
      <li><strong>규칙 3 — 핫섹션 부품 품귀 및 MEL 이연 불가:</strong> 일반 장비는 MEL(최소장비목록)로 비행을 이어가며 부품을 기다릴 수 있지만, 터빈 핫섹션 결함은 <strong><code>MEL_deferrable=False</code>로 즉시 AOG</strong>가 확정됨.</li>
      <li><strong>규칙 4 — PMA/USM 대체품의 리스사·운항사 승인 필터:</strong> OEM 품귀 시 PMA(승인 대체품)나 USM(중고 인증품)을 쓰려 해도, <strong>리스사(Lessor) 계약 조건</strong>과 <strong>Back-to-Birth 이력 추적</strong> 여부에 따라 장착 가능 여부가 갈림.</li>
    </ul>
  </li>
</ol>

<h2><span class="step-tag">STEP 5</span> Layer 2 현실 기반 가상 공급망 데이터 생성</h2>
<p><code>src/scm/build_synthetic_scm.py</code>를 작성해 Layer 1 부품 ID와 Step 4의 4대 암묵지 규칙을 결합한 현실적인 가상 공급망 데이터(<code>data/synthetic_scm/mro_supply_chain.json</code>)를 생성했습니다.</p>
<ul>
  <li><strong>기단 프로필 (2대):</strong> <code>HL7701</code> (B737-800, 자가보유, PMA 허용, AOG 손실 $12,000/h) vs <code>HL8022</code> (A320neo, GECAS 리스 기체, <strong>PMA 불허</strong>, 이중승인 필수, AOG 손실 $15,000/h)</li>
  <li><strong>부품 마스터 (8개) &amp; 동반 부품:</strong> <code>PN-HPTB-7251-OEM/PMA/USM</code> 선택 시 동반 필요 부품(<code>PN-RETAIN-7259-OEM</code> 로크 플레이트, <code>PN-SEAL-PRC-810</code> <strong>경화 10시간 씰런트</strong>)이 자동 연결됨.</li>
  <li><strong>공급사 오퍼 (5개):</strong> OEM 직구(45일 납기), PartsBase 브로커(2일 주장이나 CoC-only·신뢰도 55%), Heico PMA(3일·저렴), AerFin USM(2일 핸드캐리·이중승인·Back-to-Birth 완비), 미검증 잉여품 벤더(1일이나 이력 불완전).</li>
</ul>

<h2><span class="step-tag">STEP 6</span> Layer 3 AI 의사결정 에이전트 및 대시보드 구축</h2>
<h3>6-1. AI 에이전트 핵심 로직 (<code>src/agent/mro_supply_agent.py</code>)</h3>
<p>현장 결함(기체, 부품, 고장 유형, 목표 출고 시한)이 입력되면 에이전트는 다음 순서로 판단합니다:</p>
<ol>
  <li><strong>Layer 1 그래프 탐색:</strong> FAA 교범 기준으로 해당 부품의 고장 설명, 필요 정비 작업, 공구, 합불 기준을 가져옵니다.</li>
  <li><strong>AOG 및 동반 소모품 점검:</strong> <code>MEL_deferrable</code> 여부로 AOG를 판정하고, 동반 소모품 재고 및 씰런트 경화 시간(10h)이 목표 RTS 시한을 압박하는지 경고합니다.</li>
  <li><strong>암묵지 필터링 및 총 경제적 비용 계산:</strong> 리스사 PMA 금지, CoC-only 반려, USM 이력 누락, 브로커 리스크를 자동 탈락시킨 뒤, 통과한 후보 중 <code>부품비 + 운송비 + (리드타임 × 시간당 AOG 손실)</code>이 가장 낮은 최적안을 추천합니다.</li>
  <li><strong>Gemini 실행 브리핑:</strong> 위 구조화된 결과를 바탕으로 자재팀·정비팀용 4줄 실행 지시(Action Plan)를 생성합니다.</li>
</ol>

<pre>=== 실제 실행 테스트 결과 (HL8022 리스 기체 | 터빈 블레이드 응력 파괴 균열) ===
- AOG 판정: [IMMEDIATE AOG] MEL 이연 불가 (핫섹션 핵심 부품)
- 동반 소모품 경고: PN-SEAL-PRC-810 재고 2개 확보 (단, 경화 시간 10시간 필수 -> RTS 24h 일정 압박 주의)
- 추천 발주안: AerFin / GA Telesis USM Pool | PN-HPTB-7251-USM (핸드캐리 2일, 총 경제적 비용 $740,300)
- 자동 반려된 함정 3건:
  [X] AeroBroker (PartsBase): 단순 CoC만 제공(8130-3 누락) + 브로커 실물 미보유 리스크(55%)
  [X] Heico (FAA-PMA): 단가는 싸지만 리스사(Lessor) 계약상 PMA 장착 불허
  [X] Unverified Surplus: 1일 배송이나 이중승인 누락 + USM 이력 추적 불완전</pre>

<h3>6-2. Palantir Foundry 스타일 대시보드 UI (<code>app.py</code>)</h3>
<p>이 전 과정을 눈으로 보고 시연할 수 있도록 Streamlit 기반 대시보드(<code>http://localhost:8502</code>)를 구축했습니다.</p>
<ul>
  <li><strong>탭 1 (발주 의사결정 &amp; 액션):</strong> 기체·부품·고장·RTS 목표 시간 슬라이더 조작에 따른 실시간 발주 추천, 반려 사유 확인, PO 발행 시뮬레이션 버튼, Gemini 브리핑 생성</li>
  <li><strong>탭 2 (온톨로지 관계 지도):</strong> Layer 1(FAA 부품·고장·작업·공구)과 Layer 2(품번·공급사)를 하나의 인터랙티브 SVG 그래프로 시각화</li>
  <li><strong>탭 3 (현장 암묵지 규칙):</strong> 수집한 4대 Shadow Rules의 현장 배경과 온톨로지 반영 스펙 정리</li>
</ul>

<h2><span class="step-tag">APPENDIX</span> 현재 폴더 구조 및 파일 목록</h2>
<pre>aircraft-mro-ontology/
├── ARCHITECTURE.md                       # 3계층 운영 온톨로지 전체 설계도
├── README.md                             # 프로젝트 개요
├── app.py                                # Streamlit 대시보드 (http://localhost:8502)
├── data/
│   ├── raw_pdfs/amt_powerplant_handbook.pdf
│   ├── extracted/
│   │   ├── turbine_sections.json         # FAA 터빈 구간 92페이지 추출본
│   │   ├── turbine_ontology_pilot.json   # Layer 1 온톨로지 (20노드, 12엣지)
│   │   └── scm_shadow_rules.json         # 현장 암묵지 4대 규칙
│   ├── tacit_raw/                        # 산업 아티클 3편 + Reddit 색인 요약본
│   └── synthetic_scm/mro_supply_chain.json
└── src/
    ├── ingest/                           # PDF 수집/파싱, Gemini 추출, 암묵지 스크래핑
    ├── scm/build_synthetic_scm.py        # Layer 2 가상 공급망 생성기
    ├── agent/mro_supply_agent.py         # Layer 3 AI 의사결정 에이전트
    └── docs/generate_report_pdf.py       # 본 PDF 보고서 생성 스크립트</pre>

</body>
</html>
"""


def main():
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(HTML_CONTENT, encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        page.goto(OUT_HTML.resolve().as_uri(), wait_until="load")
        page.pdf(
            path=str(OUT_PDF),
            format="A4",
            print_background=True,
            margin={"top": "16mm", "right": "14mm", "bottom": "16mm", "left": "14mm"},
        )
        browser.close()

    print(f"PDF generated: {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
