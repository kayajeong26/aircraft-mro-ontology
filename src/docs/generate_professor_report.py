from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parents[2]
OUT_HTML = ROOT_DIR / "data" / "extracted" / "professor_briefing.html"
OUT_PDF = ROOT_DIR / "Professor_Briefing_Report.pdf"

HTML_CONTENT = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<title>항공기 MRO 운영 온톨로지 및 공급망 AI 에이전트 프로젝트 소개서</title>
<style>
  @page {
    size: A4;
    margin: 18mm 16mm 18mm 16mm;
  }
  body {
    font-family: "Malgun Gothic", "Apple SD Gothic Neo", sans-serif;
    color: #1e293b;
    line-height: 1.65;
    font-size: 10.3pt;
    margin: 0;
  }
  .header {
    border-bottom: 2.5px solid #0f172a;
    padding-bottom: 12px;
    margin-bottom: 18px;
  }
  .tag {
    display: inline-block;
    background: #1e3a8a;
    color: #ffffff;
    font-size: 8.5pt;
    font-weight: 700;
    padding: 3px 9px;
    border-radius: 4px;
    margin-bottom: 8px;
  }
  h1 {
    font-size: 18.5pt;
    margin: 2px 0 6px 0;
    color: #0f172a;
  }
  .subtitle {
    color: #475569;
    font-size: 10pt;
    margin: 0;
  }
  h2 {
    font-size: 13pt;
    color: #0f172a;
    border-left: 4px solid #1d4ed8;
    padding-left: 10px;
    margin-top: 20px;
    margin-bottom: 8px;
    page-break-after: avoid;
  }
  h3 {
    font-size: 10.8pt;
    color: #1e40af;
    margin-top: 12px;
    margin-bottom: 5px;
    page-break-after: avoid;
  }
  p { margin: 5px 0 9px 0; }
  ul, ol { margin: 5px 0 10px 0; padding-left: 20px; }
  li { margin-bottom: 4px; }
  .summary-box {
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-left: 4px solid #1d4ed8;
    padding: 10px 14px;
    border-radius: 4px;
    margin: 12px 0 16px 0;
    page-break-inside: avoid;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 14px 0;
    font-size: 9.2pt;
    page-break-inside: avoid;
  }
  th, td {
    border: 1px solid #cbd5e1;
    padding: 7px 9px;
    text-align: left;
    vertical-align: top;
  }
  th {
    background: #f1f5f9;
    color: #0f172a;
    font-weight: 700;
  }
  .case-box {
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 10px 14px;
    margin: 10px 0 14px 0;
    font-size: 9.5pt;
    page-break-inside: avoid;
  }
  .q-card {
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-radius: 6px;
    padding: 9px 12px;
    margin-bottom: 9px;
    page-break-inside: avoid;
  }
  .q-title {
    font-weight: 700;
    color: #1e3a8a;
    margin-bottom: 3px;
  }
  .page-break { page-break-before: always; }
</style>
</head>
<body>

<div class="header">
  <div class="tag">PROJECT BRIEFING &amp; ADVISORY REQUEST</div>
  <h1>항공기 MRO 운영 온톨로지 기반<br>비계획 정비(NRC) 및 부품 조달 의사결정 AI 에이전트</h1>
  <p class="subtitle">한국항공대학교 정비관리 교수님 자문 요청용 프로젝트 소개서</p>
</div>

<div class="summary-box">
  <strong>프로젝트 개요 (Executive Summary)</strong><br>
  기존 항공 AI 프로젝트들은 <em>"정비 매뉴얼 Q&amp;A 챗봇"</em>이나 <em>"개념적 프로세스 설계도"</em> 수준에서 멈추는 경우가 많습니다.
  본 프로젝트는 <strong>(1) 공개 FAA 정비 교범 PDF에서 추출한 엔지니어링 지식 그래프(Layer 1)</strong> 위에,
  <strong>(2) 실제 현장 정비사·자재팀의 실무 제약(감항 서류, 대체품, 리스사 정책, 경화 시간 등)을 반영한 공급망 데이터(Layer 2)</strong>를 결합하고,
  <strong>(3) 결함 발생 시 동반 부품·인증 서류·리스사 계약·AOG 손실 비용까지 종합해 최적 발주 액션을 제안하는 AI 에이전트(Layer 3)</strong>까지 하나로 연결한 프로토타입입니다.
</div>

<h2>1. 문제의식: 왜 '정비 지식'과 '공급망'을 하나로 이어야 하는가?</h2>
<p>항공기 정기 점검(A/C/D-Check)은 사전 계획과 자재 키팅(Kitting)이 가능하지만, 현장에서 실제 정비 소요일수(TAT)와 운항 정지(AOG)를 유발하는 핵심 원인은 <strong>점검 중 돌발적으로 발견되는 비계획 정비(NRC, Non-Routine Card)</strong>입니다.</p>
<ul>
  <li><strong>현업의 정보 단절과 비선형 판단:</strong> 결함이 발생하면 <strong>정비/기술(점검·수리 범위 및 동반 부품)</strong>, <strong>품질/계약(감항 서류 8130-3 및 리스사 계약 조건)</strong>, <strong>자재/공급(재고·대체품·리드타임)</strong> 세 축이 따로 움직입니다. 특히 실제 현장에서는 <em>자재 품귀(45일 백오더)가 거꾸로 정비 방법(교체→수리)과 품질 승인 방향을 바꾸는 등</em> 고정된 순서가 아니라 세 축이 서로를 제약합니다.</li>
  <li><strong>프로젝트 목표:</strong> 단절된 세 축을 하나의 <strong>운영 온톨로지(Operational Ontology)</strong>로 연결해, 결함 발생 즉시 <strong>정비/기술·품질/계약·자재/공급 세 축의 제약을 동시에 교차 검증하여 AOG 손실이 최소가 되는 최적의 대응 액션</strong>을 도출하는 의사결정 지원 시스템을 검증하고자 합니다.</li>
</ul>

<h2>2. 시스템 구조: 3계층 운영 온톨로지 (3-Layer Architecture)</h2>
<table>
  <thead>
    <tr><th style="width:22%">계층</th><th style="width:36%">핵심 내용 및 데이터 출처</th><th style="width:42%">역할 및 기존 연구와의 차별점</th></tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Layer 1<br>엔지니어링 지식</strong></td>
      <td>공개 FAA 정비 교범(<code>FAA-H-8083-32B</code> Powerplant, 터빈 구간)을 LLM으로 구조화 추출</td>
      <td><code>계통 → 부품 → 고장유형 → 정비작업 → 필요공구/합불기준</code>을 원문 페이지 근거와 함께 그래프화</td>
    </tr>
    <tr>
      <td><strong>Layer 2<br>공급망·실무 제약</strong></td>
      <td>현장 MRO 아티클·정비사 커뮤니티에서 도출한 4대 실무 제약을 반영한 가상 ERP/SCM 데이터</td>
      <td>단순 재고·단가뿐 아니라 <strong>8130-3 이중승인, 브로커 실물 미보유 리스크, 리스사 PMA 제한, 씰런트 경화시간</strong> 반영</td>
    </tr>
    <tr>
      <td><strong>Layer 3<br>AI 의사결정 에이전트</strong></td>
      <td>온톨로지 다중 탐색 + 비용/규정 필터링 + LLM 실행 브리핑(<code>Streamlit</code> 대시보드 구현)</td>
      <td>단순 Q&amp;A가 아니라 <strong>반려 사유 필터링, 동반 자재 일정 경고, 최적 PO 발주안</strong>까지 실행 액션 제안</td>
    </tr>
  </tbody>
</table>

<h2>3. 파일럿 구현 현황: 터빈 핫섹션(Hot Section) 시뮬레이션</h2>
<p>전체 매뉴얼이 아닌 경량 파일럿으로 FAA Powerplant 핸드북의 <strong>터빈 연소실·블레이드 검사 및 교체 구간(p.415~422)</strong>을 파싱하여 20개 노드·12개 관계의 지식 그래프를 구축했고, 이를 바탕으로 리스 기체와 자가보유 기체 간 발주 판단 차이를 시연할 수 있는 프로토타입을 완성했습니다.</p>

<div class="case-box">
  <strong>[시연 시나리오] 리스 기체(HL8022, A320neo) — 터빈 블레이드 응력 파괴 균열(Stress Rupture Cracks) 발생</strong>
  <ul style="margin-bottom:0;">
    <li><strong>Layer 1 판단:</strong> 터빈 블레이드(<code>p.418~419</code>) 핫섹션 핵심 부품으로 분류 → <strong>MEL 이연 불가, 즉시 AOG 판정</strong> (시간당 손실 $15,000 가정).</li>
    <li><strong>동반 자재 및 일정 경고:</strong> 로크 플레이트(창고 4개) 외 고온용 씰런트(<code>PRC-DeSoto</code>)는 재고 2개가 있으나, <strong>최소 경화 시간(Cure Time) 10시간 필수</strong>로 목표 출고 시한(24h) 압박 경고를 자동 출력.</li>
    <li><strong>실무 제약 기반 대안 필터링 (3건 자동 반려):</strong>
      <ul>
        <li><em>PartsBase 브로커 (2일 납기):</em> 단순 CoC만 제공(<code>8130-3</code> 누락) 및 실물 재고 미보유 리스크로 반려</li>
        <li><em>Heico PMA 대체품 (3일, 최저가):</em> 리스사(GECAS) 계약상 PMA 장착 불허 조건으로 반려</li>
        <li><em>미검증 잉여품 벤더 (1일):</em> <code>8130-3</code> 이중 승인 누락 및 USM <em>Back-to-Birth</em> 이력 불완전으로 반려</li>
      </ul>
    </li>
    <li><strong>최종 추천 액션:</strong> 이중 승인과 이력 추적이 완비된 <strong>AerFin USM Pool (핸드캐리 2일, 총 경제적 비용 $740,300)</strong> 발주 추천 및 자재팀/정비팀용 실행 지시(Action Plan) 생성.</li>
  </ul>
</div>

<div class="page-break"></div>

<h2>4. 현재 프로토타입의 한계 및 교수님께 여쭙고 싶은 자문 포인트</h2>
<p>현재까지는 공개 교범(FAA)과 외부 산업 자료를 기반으로 뼈대를 세운 상태입니다. 실제 항공사·MRO 현장의 시각에서 보셨을 때 <strong>가장 비현실적이거나 보완이 필요한 지점</strong>을 짚어주시면, 그 피드백을 온톨로지 규칙과 에이전트 로직에 직접 반영하여 완성도를 높이고자 합니다.</p>

<div class="q-card">
  <div class="q-title">Q1. 비계획 정비(NRC) 발생 시 실제 가장 아픈 자재·정비 병목은 무엇인가요?</div>
  현재 파일럿에서는 '주 부품 품귀'와 '동반 소모품(씰런트) 경화 대기시간'을 병목으로 모델링했습니다. 실제 중정비(C/D-Check)나 엔진 정비 현장에서 NRC가 떴을 때, 현장 플래너와 정비팀이 가장 많은 시간을 허비하는 지점(예: 특수공구 공유/교정, 엔지니어링 기술검토 대기, 소모품/하드웨어 키팅 누락 등)은 어디인지 여쭙고 싶습니다.
</div>

<div class="q-card">
  <div class="q-title">Q2. PMA · USM 대체품 및 감항 서류(8130-3) 판단 기준이 현업과 맞는지요?</div>
  프로토타입에서는 리스사 계약에 따른 PMA 제한과 <code>8130-3 / EASA Form 1</code> 이중 승인 여부를 필터로 두었습니다. 실제 현업에서 대체품이나 중고품(USM)을 긴급 투입할 때, 시스템이 반드시 추가로 체크해야 할 실무 규정(예: LLP 잔여 사이클, DER 수리 승인 범위, 국토교통부/항공청 기준 등)이 있다면 조언 부탁드립니다.
</div>

<div class="q-card">
  <div class="q-title">Q3. AOG 상황에서의 실제 조달 대안 우선순위는 어떻게 결정되나요?</div>
  현재 에이전트는 '부품비 + 운송비 + 시간당 AOG 손실'의 단순 합산 비용으로 최적안을 고릅니다. 실제 MRO 현장에서는 신규 발주(NFO/OBC) 외에도 로터블 교환(Exchange), 타 기체 부품 전용(Cannibalization), 풀(Pool) 계약 활용 등 여러 선택지가 있을 텐데, 실무에서는 어떤 우선순위와 제약으로 이를 결정하시는지 궁금합니다.
</div>

<div class="q-card">
  <div class="q-title">Q4. 향후 프로젝트 범위(Scope)와 검증 방향에 대한 조언</div>
  학생 수준의 프로토타입이지만 실제 현업에 가까운 문제 해결 도구를 목표로 하고 있습니다. 향후 이 시스템을 발전시킬 때 <strong>(1) Line 정비 vs Base(중정비) 중 어디에 초점을 맞추는 것이 좋을지</strong>, 그리고 <strong>(2) 엔진/착륙장치/항공전자(Avionics) 중 어떤 계통이 공급망 연동 효과가 가장 큰지</strong> 교수님의 고견을 듣고 싶습니다.
</div>

<h2>5. 선행 연구(HALO) 리뷰 기반 향후 고도화 아이디어</h2>
<p>최근 UIST 2026에 채택된 인간–AI 공동 추론 연구(<em>HALO: Interactive Co-abductive Reasoning</em>, Jeon et al.)를 리뷰한 결과, 전문가가 AI 제안을 수동적으로 받지 않고 제약을 조율하며 의사결정을 내리도록 돕는 아래 두 가지 설계 패턴을 본 MRO 대시보드 고도화 아이디어로 도출했습니다.</p>
<ul>
  <li><strong><code>MolCluster</code> 패턴 → 대안 시나리오 비교 UI:</strong> 현재처럼 '1등 추천안 + 나머지 반려 목록'만 제시하는 대신, <strong>납기 최우선 / 비용 최우선 / 서류 안전</strong> 등 목표 기준별로 조달 대안들을 군집화(Clustering)해 한눈에 트레이드오프를 비교할 수 있도록 개선.</li>
  <li><strong><code>MolSynthesis</code> 패턴 → What-If 조합 시뮬레이터:</strong> 정비·자재 담당자가 <em>"만약 부품은 USM으로 두고, 운송만 NFO에서 핸드캐리(OBC)로 바꾸면 AOG 손실과 RTS 시간이 실시간으로 어떻게 변하지?"</em>를 클릭으로 조합해 보며 실시간 비용·일정 점수 변화를 확인하고 최종 승인할 수 있도록 확장.</li>
  <li><strong>앞단 고장 예측(PHM/RUL) 연계 → 선제 발주(Pre-emptive) vs 긴급 AOG 자동 전환:</strong> 향후 앞단에 잔여수명(RUL) 예측 모델(예: NASA C-MAPSS 터보팬 데이터 기반)을 연결하여, 잔여 수명이 충분할 때는 AOG 손실 없이 저비용 OEM 선제 발주 모드로, 시한이 촉박할 때는 즉시 AOG 핸드캐리 모드로 자동 전환하는 엔드투엔드 파이프라인으로 확장.</li>
</ul>

<div class="summary-box" style="margin-top: 18px;">
  <strong>향후 계획:</strong> 교수님과의 면담에서 주신 현장 피드백을 반영해 온톨로지 스키마와 공급망 의사결정 규칙을 1차 고도화한 뒤, <strong>Supply Chain AI Agent 수업 프로젝트</strong> 및 <strong>봄학기 MLOps 파이프라인 구축(자동 파싱·배포·평가)</strong>까지 연결해 발전시킬 예정입니다.
</div>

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

    print(f"Professor briefing PDF generated: {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
