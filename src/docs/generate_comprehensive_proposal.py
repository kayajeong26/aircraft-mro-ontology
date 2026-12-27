from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parents[2]
DEMO_HTML = ROOT_DIR / "MRO_Dashboard_Demo.html"
DEMO_PNG = ROOT_DIR / "data" / "extracted" / "demo_preview.png"
OUT_HTML = ROOT_DIR / "data" / "extracted" / "comprehensive_proposal.html"
OUT_PDF = ROOT_DIR / "MRO_Project_Comprehensive_Proposal.pdf"


def capture_demo_screenshot():
    DEMO_PNG.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 820})
        page.goto(DEMO_HTML.resolve().as_uri(), wait_until="load")
        page.wait_for_timeout(400)
        page.screenshot(path=str(DEMO_PNG), full_page=False)
        browser.close()


def build_html(img_uri: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<title>항공기 비계획 정비(NRC) 및 자재 조달 의사결정 지원 AI 프로젝트</title>
<style>
  @page {{
    size: A4;
    margin: 0;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Malgun Gothic", -apple-system, BlinkMacSystemFont, sans-serif;
    color: #111827;
    margin: 0;
    padding: 0;
    font-size: 9.1pt;
    line-height: 1.54;
    background: #ffffff;
  }}
  .page {{
    width: 210mm;
    min-height: 297mm;
    padding: 15mm 16mm 14mm 16mm;
    position: relative;
  }}
  .page-break {{ page-break-before: always; }}

  h1 {{
    font-size: 15.2pt;
    font-weight: 700;
    margin: 0 0 4px 0;
    color: #111827;
    word-break: keep-all;
  }}
  .subtitle {{
    font-size: 8.6pt;
    color: #4b5563;
    margin: 0 0 8px 0;
    padding-bottom: 8px;
    border-bottom: 1.5px solid #111827;
  }}
  .summary {{
    background: #f8fafc;
    border: 1px solid #d1d5db;
    border-left: 3.5px solid #111827;
    padding: 8px 12px;
    margin-bottom: 12px;
    font-size: 8.9pt;
    word-break: keep-all;
  }}

  .sec-box {{
    border: 1px solid #9ca3af;
    margin-bottom: 11px;
    page-break-inside: avoid;
  }}
  .sec-head {{
    background: #f3f4f6;
    border-bottom: 1px solid #9ca3af;
    padding: 5px 10px;
    font-size: 10.2pt;
    font-weight: 700;
    color: #111827;
  }}
  .sec-body {{
    padding: 9px 11px;
  }}

  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin-bottom: 8px;
  }}
  .sub-box {{
    border: 1px solid #d1d5db;
    padding: 7px 10px;
    background: #ffffff;
    font-size: 8.5pt;
  }}
  .sub-box strong.head {{
    display: block;
    font-size: 8.8pt;
    margin-bottom: 4px;
    color: #111827;
  }}
  ul {{
    margin: 0;
    padding-left: 15px;
  }}
  li {{
    margin-bottom: 3px;
    word-break: keep-all;
  }}

  .fig-cap {{
    text-align: center;
    font-size: 8.1pt;
    color: #374151;
    font-weight: 600;
    margin-top: 4px;
  }}

  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.4pt;
    margin-top: 6px;
  }}
  th, td {{
    border: 1px solid #9ca3af;
    padding: 5px 7px;
    text-align: left;
    vertical-align: top;
    word-break: keep-all;
  }}
  th {{
    background: #f3f4f6;
    font-weight: 700;
    color: #111827;
  }}
  td:first-child {{
    white-space: nowrap;
    font-weight: 700;
  }}

  .pilot-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin-top: 8px;
  }}
  .demo-img-wrap {{
    border: 1px solid #d1d5db;
    padding: 4px;
    background: #090d16;
    text-align: center;
  }}
  .demo-img-wrap img {{
    width: 100%;
    height: auto;
    display: block;
  }}
  .demo-cap {{
    font-size: 7.6pt;
    color: #cbd5e1;
    padding-top: 3px;
  }}

  .q-item {{
    border: 1px solid #d1d5db;
    padding: 6px 9px;
    margin-bottom: 6px;
    font-size: 8.5pt;
    word-break: keep-all;
  }}
  .q-item strong {{
    display: block;
    margin-bottom: 2px;
    color: #111827;
  }}
  .ext-box {{
    border: 1px solid #9ca3af;
    background: #f8fafc;
    padding: 7px 10px;
    font-size: 8.4pt;
    margin-top: 7px;
    word-break: keep-all;
  }}
  .foot {{
    position: absolute;
    bottom: 8mm;
    left: 16mm;
    right: 16mm;
    display: flex;
    justify-content: space-between;
    font-size: 7.6pt;
    color: #6b7280;
    border-top: 1px solid #e5e7eb;
    padding-top: 4px;
  }}
</style>
</head>
<body>

<!-- PAGE 1 -->
<div class="page">
  <h1>항공기 비계획 정비(NRC) 및 자재 조달 의사결정 지원 AI 프로젝트</h1>
  <div class="subtitle">소속: UChicago 데이터사이언스 석사(MS-ADS) · 항공우주공학 기반 &nbsp;|&nbsp; 첨부 시연물: MRO_Dashboard_Demo.html</div>

  <div class="summary">
    <strong>[핵심 요약]</strong> 본 과제는 비계획 정비(NRC) 발생 시 개별적으로 관리되던 <strong>정비 교범(기술) · 감항 서류 및 리스 계약(품질) · 창고 재고 및 납기(자재)</strong> 정보를 하나의 연결 지도(온톨로지)로 통합하여, 실무자가 AI와 함께 대안을 검증하고 적법한 발주·수리 결정을 내리도록 지원하는 협업형 프로토타입임.
  </div>

  <div class="sec-box">
    <div class="sec-head">Ⅰ. 추진 배경 및 필요성</div>
    <div class="sec-body">
      <div class="grid-2">
        <div class="sub-box">
          <strong class="head">기존 접근의 한계 (AS-IS)</strong>
          <ul>
            <li><strong>매뉴얼 챗봇:</strong> 고장 원인만 안내할 뿐 재고·계약·발주 실행으로 미연결</li>
            <li><strong>단독 예측(PHM):</strong> 고장 시점 예측에 머물며 후속 조달 대안 제시 부재</li>
            <li><strong>블랙박스 자동화:</strong> 판단 근거가 불투명하여 현장 실무자의 신뢰 확보 곤란</li>
          </ul>
        </div>
        <div class="sub-box">
          <strong class="head">본 과제의 해결 방향 (TO-BE)</strong>
          <ul>
            <li><strong>3축 동시 교차 검증:</strong> 정비·품질·자재 제약을 통합 연결 지도로 모델링</li>
            <li><strong>실무자 개입 구조:</strong> 주요 분기점에서 현장 담당자가 직접 조건 조정 및 승인</li>
            <li><strong>정비 환경 맞춤 필터:</strong> 기종·정비유형별 필요 제약만 선별 노출해 인지 부하 경감</li>
          </ul>
        </div>
      </div>

      <svg viewBox="0 0 680 128" style="width:100%; height:auto; display:block; margin-top:4px;">
        <defs>
          <marker id="arr" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
            <path d="M0,0 L6,3 L0,6 Z" fill="#111827"/>
          </marker>
        </defs>
        <rect x="12" y="8" width="185" height="44" fill="#ffffff" stroke="#111827" stroke-width="1.3"/>
        <text x="104" y="26" font-size="9.5" font-weight="700" text-anchor="middle" fill="#111827">1. 정비 / 기술 (Engineering)</text>
        <text x="104" y="41" font-size="7.8" text-anchor="middle" fill="#4b5563">점검 범위 · 수리/교체 · 동반 소모품</text>

        <rect x="247" y="8" width="186" height="44" fill="#f3f4f6" stroke="#111827" stroke-width="1.8"/>
        <text x="340" y="26" font-size="9.5" font-weight="700" text-anchor="middle" fill="#111827">통합 연결 지도 (Ontology)</text>
        <text x="340" y="41" font-size="7.8" text-anchor="middle" fill="#374151">AOG 손실 최소화 의사결정</text>

        <rect x="483" y="8" width="185" height="44" fill="#ffffff" stroke="#111827" stroke-width="1.3"/>
        <text x="575" y="26" font-size="9.5" font-weight="700" text-anchor="middle" fill="#111827">2. 품질 / 계약 (Compliance)</text>
        <text x="575" y="41" font-size="7.8" text-anchor="middle" fill="#4b5563">8130-3 이중승인 · 리스사 PMA 제한</text>

        <rect x="247" y="76" width="186" height="44" fill="#ffffff" stroke="#111827" stroke-width="1.3"/>
        <text x="340" y="94" font-size="9.5" font-weight="700" text-anchor="middle" fill="#111827">3. 자재 / 공급 (Supply Chain)</text>
        <text x="340" y="109" font-size="7.8" text-anchor="middle" fill="#4b5563">재고 · 리드타임 · 경화시간(10h)</text>

        <line x1="197" y1="30" x2="245" y2="30" stroke="#111827" stroke-width="1.2" marker-end="url(#arr)"/>
        <line x1="483" y1="30" x2="435" y2="30" stroke="#111827" stroke-width="1.2" marker-end="url(#arr)"/>
        <line x1="340" y1="52" x2="340" y2="74" stroke="#111827" stroke-width="1.2" marker-end="url(#arr)"/>

        <polyline points="247,98 104,98 104,54" fill="none" stroke="#4b5563" stroke-width="1.1" stroke-dasharray="3,3" marker-end="url(#arr)"/>
        <text x="175" y="92" font-size="7.5" text-anchor="middle" fill="#374151">자재 품귀 시 정비방법 역전</text>

        <polyline points="433,98 575,98 575,54" fill="none" stroke="#4b5563" stroke-width="1.1" stroke-dasharray="3,3" marker-end="url(#arr)"/>
        <text x="504" y="92" font-size="7.5" text-anchor="middle" fill="#374151">대체품 긴급 특별승인 검토</text>
      </svg>
      <div class="fig-cap">[그림 1] 비계획 정비(NRC) 발생 시 세 축의 비선형 상호 제약 및 역방향 피드백 구조</div>
    </div>
  </div>

  <div class="sec-box">
    <div class="sec-head">Ⅱ. 현장 실무 제약 및 모델링 규칙</div>
    <div class="sec-body">
      <div style="font-size:8.6pt; margin-bottom:4px;">공개 FAA 교범(FAA-H-8083-32B)과 MRO 현업 문헌 분석을 통해 도출한 4대 실무 병목 규칙을 시스템에 반영함.</div>
      <table>
        <thead>
          <tr><th style="width:16%">제약 영역</th><th style="width:48%">현장 실무 병목</th><th style="width:36%">시스템 반영 규칙</th></tr>
        </thead>
        <tbody>
          <tr>
            <td>감항 서류</td>
            <td>단순 CoC만 제출되거나 8130-3 / EASA Form 1 이중승인 누락 시 입고 반려</td>
            <td>출고·장착 전 감항 서류 무결성 강제 검증</td>
          </tr>
          <tr>
            <td>계약 / 대체품</td>
            <td>OEM 장기 백오더 시 PMA·USM 탐색이 필요하나 리스사 계약별 허용 기준 상이</td>
            <td>기체별 리스 계약(PMA 허용 여부) 자동 대조</td>
          </tr>
          <tr>
            <td>소모품 / 공정</td>
            <td>고온용 씰런트 등 부수 자재의 유통기한 및 최소 경화 시간(8~12h)이 출고 압박</td>
            <td>동반 자재 경화 시간 기반 일정 경고 연동</td>
          </tr>
          <tr>
            <td>비행 가용성</td>
            <td>일반 보조장비는 MEL 이연이 가능하나 터빈 핫섹션 결함은 즉시 AOG 확정</td>
            <td>MEL 이연 불가 품목 판별 시 즉시 AOG 전환</td>
          </tr>
          <tr>
            <td>위치 · 수리역량</td>
            <td>본사(Main Base)와 외지 공항(Remote), 자체 Shop 수리 가능 여부에 따라 비용·납기 급변</td>
            <td>위치별 할증·통관지연 및 자체 Shop 수리 경로 분기</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>

  <div class="foot">
    <span>UChicago MS in Applied Data Science · 항공우주 MRO 프로젝트</span>
    <span>1 / 2</span>
  </div>
</div>

<!-- PAGE 2 -->
<div class="page page-break">
  <div class="sec-box">
    <div class="sec-head">Ⅲ. 시스템 의사결정 흐름 및 터빈 파일럿 시연 결과</div>
    <div class="sec-body">
      <svg viewBox="0 0 680 124" style="width:100%; height:auto; display:block;">
        <defs>
          <marker id="arr2" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
            <path d="M0,0 L6,3 L0,6 Z" fill="#111827"/>
          </marker>
        </defs>
        <rect x="10" y="6" width="660" height="24" fill="#f3f4f6" stroke="#111827" stroke-width="1"/>
        <text x="340" y="21" font-size="8.6" font-weight="700" text-anchor="middle" fill="#111827">맞춤형 화면 필터 (Context): 기종 · Line/Base · 주/야간 · 자가/리스 조건으로 화면 및 제약 범위 축소</text>

        <rect x="10" y="42" width="116" height="46" fill="#ffffff" stroke="#4b5563" stroke-width="1" stroke-dasharray="3,2"/>
        <text x="68" y="59" font-size="8.5" font-weight="700" text-anchor="middle" fill="#111827">사전 예측 (확장)</text>
        <text x="68" y="72" font-size="7.3" text-anchor="middle" fill="#4b5563">센서 잔여수명 예측</text>
        <text x="68" y="82" font-size="7.3" text-anchor="middle" fill="#4b5563">선제 vs AOG 분기</text>

        <rect x="146" y="42" width="116" height="46" fill="#ffffff" stroke="#111827" stroke-width="1.2"/>
        <text x="204" y="59" font-size="8.5" font-weight="700" text-anchor="middle" fill="#111827">매뉴얼 지식</text>
        <text x="204" y="72" font-size="7.3" text-anchor="middle" fill="#4b5563">FAA 교범 그래프</text>
        <text x="204" y="82" font-size="7.3" text-anchor="middle" fill="#4b5563">부품·고장·공구·기준</text>

        <rect x="282" y="42" width="116" height="46" fill="#ffffff" stroke="#111827" stroke-width="1.2"/>
        <text x="340" y="59" font-size="8.5" font-weight="700" text-anchor="middle" fill="#111827">공급망·규정 DB</text>
        <text x="340" y="72" font-size="7.3" text-anchor="middle" fill="#4b5563">재고 · 8130-3 · 계약</text>
        <text x="340" y="82" font-size="7.3" text-anchor="middle" fill="#4b5563">대체품 · 리드타임</text>

        <rect x="418" y="42" width="116" height="46" fill="#111827" stroke="#111827" stroke-width="1.2"/>
        <text x="476" y="59" font-size="8.5" font-weight="700" text-anchor="middle" fill="#ffffff">의사결정 AI</text>
        <text x="476" y="72" font-size="7.3" text-anchor="middle" fill="#e5e7eb">대안 비교·비용 계산</text>
        <text x="476" y="82" font-size="7.3" text-anchor="middle" fill="#e5e7eb">What-If 시뮬레이션</text>

        <rect x="554" y="42" width="116" height="46" fill="#f3f4f6" stroke="#111827" stroke-width="1.5"/>
        <text x="612" y="59" font-size="8.5" font-weight="700" text-anchor="middle" fill="#111827">실무자 최종 승인</text>
        <text x="612" y="72" font-size="7.3" text-anchor="middle" fill="#374151">발주 승인 또는</text>
        <text x="612" y="82" font-size="7.3" text-anchor="middle" fill="#374151">수리(DER) 검토 전환</text>

        <line x1="126" y1="65" x2="144" y2="65" stroke="#111827" stroke-width="1.2" marker-end="url(#arr2)"/>
        <line x1="262" y1="65" x2="280" y2="65" stroke="#111827" stroke-width="1.2" marker-end="url(#arr2)"/>
        <line x1="398" y1="65" x2="416" y2="65" stroke="#111827" stroke-width="1.2" marker-end="url(#arr2)"/>
        <line x1="534" y1="65" x2="552" y2="65" stroke="#111827" stroke-width="1.2" marker-end="url(#arr2)"/>

        <polyline points="612,88 612,107 476,107 476,90" fill="none" stroke="#4b5563" stroke-width="1.1" stroke-dasharray="3,3" marker-end="url(#arr2)"/>
        <text x="544" y="119" font-size="7.5" text-anchor="middle" fill="#374151">실무자 조건 조정 · 재탐색 루프</text>
      </svg>
      <div class="fig-cap">[그림 2] 5단계 통합 의사결정 및 실무자 재탐색 협업 흐름</div>

      <div class="pilot-grid">
        <div class="sub-box">
          <strong class="head">터빈 핫섹션 시연 사례 (리스 기체 HL8022)</strong>
          <ul>
            <li><strong>상황:</strong> A320neo 터빈 블레이드 응력 파괴 균열 (FAA 교범 p.418~419)</li>
            <li><strong>판정:</strong> MEL 이연 불가 → 즉시 AOG 확정 (시간당 $15,000 손실 반영)</li>
            <li><strong>제약 필터링:</strong> PartsBase 브로커(8130-3 누락) 반려, Heico PMA(리스사 불허) 반려, 미검증 벤더(이력 누락) 반려</li>
            <li><strong>최종 제안:</strong> 이중승인·이력 완비된 <strong>AerFin USM Pool($740,300)</strong> 도출 및 씰런트 10h 경화 경고</li>
          </ul>
        </div>
        <div class="demo-img-wrap">
          <img src="{img_uri}" alt="MRO Dashboard Demo"/>
          <div class="demo-cap">첨부 인터랙티브 시연 화면 (MRO_Dashboard_Demo.html)</div>
        </div>
      </div>
    </div>
  </div>

  <div class="sec-box">
    <div class="sec-head">Ⅳ. 현장 자문 반영 범위 확정 및 산학 연계 방안</div>
    <div class="sec-body">
      <div class="q-item">
        <strong>1. 대상 범위 명확화: 엔진 부품 중심 Line(운항정비) vs. Shop(OVHL) 이원화</strong>
        비계획 비용 비중이 가장 큰 엔진 부품을 중심으로, Line(본사/외지 공항별 AOG 긴급 조달)과 Engine Shop(LLP 계획 장탈 및 30% 비계획 장탈 대응·자체 수리 능력 반영)을 명확히 구분하여 모델링함.
      </div>
      <div class="q-item">
        <strong>2. Global Network 기반 Smart Inventory 시뮬레이션</strong>
        단일 결함 대응을 넘어, 연간 120엔진 수리(비계획 30%) 시나리오에서 적정 Reorder Level 유지와 Global Pool/Aftermarket 네트워크 활용을 결합하여 재고 유지비와 AOG 손실을 동시 최소화하는 시뮬레이션 포함.
      </div>
      <div class="q-item">
        <strong>3. 추가 실무 정합성 검증 포인트</strong>
        항공사의 Flight Route·운항시간별 OVHL 주기 변화 및 Support Program(PBH/Pool) 계약 조건을 온톨로지 규칙에 추가 정교화 예정.
      </div>
      <div class="ext-box">
        <strong>[향후 계획 및 산학 캡스톤 연계 검토]</strong> 현장 자문 결과를 반영하여 봄학기 MLOps 과정과 연계한 사전 고장 예측 체계를 결합할 예정임. 아울러 2027년 3월 개시되는 시카고대 MS-ADS 산학 캡스톤(4인 팀 · 2개 쿼터 · 1월 27일 제안 마감)은 익명화 샘플 데이터로 실무 솔루션을 구축하는 과정이며, 보안 요구 시 <strong>배정 학생 4인에 한해 NDA를 체결하고 교수진 및 교직원은 데이터에 비접근함</strong>. 본 과제의 실무 검증 또는 소규모 산학 협력에 관심을 가질 만한 항공·MRO 유관 기관 및 현업 관계자 연계를 요청함.
      </div>
    </div>
  </div>

  <div class="foot">
    <span>첨부 데모(MRO_Dashboard_Demo.html)는 별도 설치 없이 웹 브라우저에서 즉시 실행 가능합니다.</span>
    <span>2 / 2</span>
  </div>
</div>

</body>
</html>
"""


def main():
    capture_demo_screenshot()
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build_html(DEMO_PNG.resolve().as_uri()), encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        page.goto(OUT_HTML.resolve().as_uri(), wait_until="load")
        page.pdf(
            path=str(OUT_PDF),
            format="A4",
            print_background=True,
            margin={"top": "0mm", "right": "0mm", "bottom": "0mm", "left": "0mm"},
        )
        browser.close()

    print(f"Final B&W flowchart PDF generated: {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
