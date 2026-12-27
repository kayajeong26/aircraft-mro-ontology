from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor
from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parents[2]
EXTRACT_DIR = ROOT_DIR / "data" / "extracted"
FIG1_PNG = EXTRACT_DIR / "fig1_3axis.png"
FIG2_PNG = EXTRACT_DIR / "fig2_5layer.png"
DEMO_PNG = EXTRACT_DIR / "demo_preview.png"
OUT_DOCX = ROOT_DIR / "MRO_Project_Comprehensive_Proposal.docx"

FIG1_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 680 128" width="1360" height="256" style="background:#ffffff;font-family:'Malgun Gothic',sans-serif;">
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
</svg>"""

FIG2_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 680 124" width="1360" height="248" style="background:#ffffff;font-family:'Malgun Gothic',sans-serif;">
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
</svg>"""


def render_svgs():
    EXTRACT_DIR.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        for svg_str, out_path, w, h in [
            (FIG1_SVG, FIG1_PNG, 1360, 256),
            (FIG2_SVG, FIG2_PNG, 1360, 248),
        ]:
            page = browser.new_page(viewport={"width": w, "height": h})
            page.set_content(f"<html><body style='margin:0;background:#fff;'>{svg_str}</body></html>")
            page.screenshot(path=str(out_path))
            page.close()
        browser.close()


def shade_cell(cell, color_hex: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_borders(cell, color="9CA3AF", sz="4"):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tcPr.append(borders)


def add_section_heading(doc: Document, title: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(title)
    run.bold = True
    run.font.name = "Malgun Gothic"
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(0x11, 0x18, 0x27)
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="111827"/></w:pBdr>')
    p._p.get_or_add_pPr().append(pBdr)


def add_bullet(doc: Document, bold_prefix: str, text: str):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(2)
    if bold_prefix:
        r1 = p.add_run(bold_prefix)
        r1.bold = True
        r1.font.name = "Malgun Gothic"
        r1.font.size = Pt(9.2)
    r2 = p.add_run(text)
    r2.font.name = "Malgun Gothic"
    r2.font.size = Pt(9.2)


def main():
    render_svgs()

    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.6)
        sec.bottom_margin = Inches(0.6)
        sec.left_margin = Inches(0.65)
        sec.right_margin = Inches(0.65)

    style = doc.styles["Normal"]
    style.font.name = "Malgun Gothic"
    style.font.size = Pt(9.2)
    style.font.color.rgb = RGBColor(0x11, 0x18, 0x27)

    # Title
    t = doc.add_paragraph()
    t.paragraph_format.space_after = Pt(2)
    tr = t.add_run("항공기 비계획 정비(NRC) 및 자재 조달 의사결정 지원 AI 프로젝트")
    tr.bold = True
    tr.font.name = "Malgun Gothic"
    tr.font.size = Pt(15)

    sub = doc.add_paragraph()
    sub.paragraph_format.space_after = Pt(8)
    sr = sub.add_run("소속: UChicago 데이터사이언스 석사(MS-ADS) · 항공우주공학 기반  |  첨부 시연물: MRO_Dashboard_Demo.html")
    sr.font.name = "Malgun Gothic"
    sr.font.size = Pt(8.5)
    sr.font.color.rgb = RGBColor(0x4B, 0x55, 0x63)

    # Summary Box
    sum_tbl = doc.add_table(rows=1, cols=1)
    sum_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    sc = sum_tbl.cell(0, 0)
    shade_cell(sc, "F8FAFC")
    set_cell_borders(sc, color="9CA3AF", sz="4")
    sp = sc.paragraphs[0]
    sp.paragraph_format.space_before = Pt(2)
    sp.paragraph_format.space_after = Pt(2)
    r_b = sp.add_run("[핵심 요약] ")
    r_b.bold = True
    r_b.font.size = Pt(9.2)
    sp.add_run(
        "본 과제는 비계획 정비(NRC) 발생 시 개별적으로 관리되던 정비 교범(기술) · 감항 서류 및 리스 계약(품질) · 창고 재고 및 납기(자재) 정보를 하나의 연결 지도(온톨로지)로 통합하여, 실무자가 AI와 함께 대안을 검증하고 적법한 발주·수리 결정을 내리도록 지원하는 협업형 프로토타입임."
    ).font.size = Pt(9.2)

    # Section I
    add_section_heading(doc, "Ⅰ. 추진 배경 및 필요성")
    comp_tbl = doc.add_table(rows=2, cols=2)
    comp_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers = ["기존 접근의 한계 (AS-IS)", "본 과제의 해결 방향 (TO-BE)"]
    for idx, h in enumerate(headers):
        c = comp_tbl.cell(0, idx)
        shade_cell(c, "F3F4F6")
        set_cell_borders(c)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(1)
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(9)

    as_is = [
        ("매뉴얼 챗봇: ", "고장 원인만 안내할 뿐 재고·계약·발주 실행으로 미연결"),
        ("단독 예측(PHM): ", "고장 시점 예측에 머물며 후속 조달 대안 제시 부재"),
        ("블랙박스 자동화: ", "판단 근거가 불투명하여 현장 실무자의 신뢰 확보 곤란"),
    ]
    to_be = [
        ("3축 동시 교차 검증: ", "정비·품질·자재 제약을 통합 연결 지도로 모델링"),
        ("실무자 개입 구조: ", "주요 분기점에서 현장 담당자가 직접 조건 조정 및 승인"),
        ("정비 환경 맞춤 필터: ", "기종·정비유형별 필요 제약만 선별 노출해 인지 부하 경감"),
    ]
    for col_idx, items in enumerate([as_is, to_be]):
        c = comp_tbl.cell(1, col_idx)
        set_cell_borders(c)
        for i, (b, txt) in enumerate(items):
            p = c.paragraphs[0] if i == 0 else c.add_paragraph()
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            r1 = p.add_run("• " + b)
            r1.bold = True
            r1.font.size = Pt(8.5)
            r2 = p.add_run(txt)
            r2.font.size = Pt(8.5)

    p_fig1 = doc.add_paragraph()
    p_fig1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig1.paragraph_format.space_before = Pt(6)
    p_fig1.paragraph_format.space_after = Pt(2)
    p_fig1.add_run().add_picture(str(FIG1_PNG), width=Inches(6.8))

    cap1 = doc.add_paragraph("[그림 1] 비계획 정비(NRC) 발생 시 세 축의 비선형 상호 제약 및 역방향 피드백 구조")
    cap1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap1.runs[0].font.size = Pt(8.2)
    cap1.paragraph_format.space_after = Pt(4)

    # Section II
    add_section_heading(doc, "Ⅱ. 현장 실무 제약 및 모델링 규칙")
    intro2 = doc.add_paragraph("공개 FAA 교범(FAA-H-8083-32B)과 MRO 현업 문헌 분석을 통해 도출한 4대 실무 병목 규칙을 시스템에 반영함.")
    intro2.runs[0].font.size = Pt(8.8)
    intro2.paragraph_format.space_after = Pt(4)

    rules_rows = [
        ("제약 영역", "현장 실무 병목", "시스템 반영 규칙"),
        ("감항 서류", "단순 CoC만 제출되거나 8130-3 / EASA Form 1 이중승인 누락 시 입고 반려", "출고·장착 전 감항 서류 무결성 강제 검증"),
        ("계약 / 대체품", "OEM 장기 백오더 시 PMA·USM 탐색이 필요하나 리스사 계약별 허용 기준 상이", "기체별 리스 계약(PMA 허용 여부) 자동 대조"),
        ("소모품 / 공정", "고온용 씰런트 등 부수 자재의 유통기한 및 최소 경화 시간(8~12h)이 출고 압박", "동반 자재 경화 시간 기반 일정 경고 연동"),
        ("비행 가용성", "일반 보조장비는 MEL 이연이 가능하나 터빈 핫섹션 결함은 즉시 AOG 확정", "MEL 이연 불가 품목 판별 시 즉시 AOG 전환"),
        ("위치 · 수리역량", "본사(Main Base)와 외지 공항(Remote), 자체 Shop 수리 가능 여부에 따라 비용·납기 급변", "위치별 할증·통관지연 및 자체 Shop 수리 경로 분기"),
    ]
    r_tbl = doc.add_table(rows=len(rules_rows), cols=3)
    r_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    widths = [Inches(1.1), Inches(3.3), Inches(2.5)]
    for r_i, row in enumerate(rules_rows):
        for c_i, val in enumerate(row):
            cell = r_tbl.cell(r_i, c_i)
            cell.width = widths[c_i]
            set_cell_borders(cell)
            if r_i == 0:
                shade_cell(cell, "F3F4F6")
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            run = p.add_run(val)
            run.font.size = Pt(8.5)
            if r_i == 0 or c_i == 0:
                run.bold = True

    doc.add_page_break()

    # Section III
    add_section_heading(doc, "Ⅲ. 시스템 의사결정 흐름 및 터빈 파일럿 시연 결과")
    p_fig2 = doc.add_paragraph()
    p_fig2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig2.paragraph_format.space_before = Pt(4)
    p_fig2.paragraph_format.space_after = Pt(2)
    p_fig2.add_run().add_picture(str(FIG2_PNG), width=Inches(6.8))

    cap2 = doc.add_paragraph("[그림 2] 5단계 통합 의사결정 및 실무자 재탐색 협업 흐름")
    cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap2.runs[0].font.size = Pt(8.2)
    cap2.paragraph_format.space_after = Pt(6)

    pilot_tbl = doc.add_table(rows=1, cols=2)
    pilot_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c_left, c_right = pilot_tbl.cell(0, 0), pilot_tbl.cell(0, 1)
    c_left.width = Inches(3.5)
    c_right.width = Inches(3.4)
    set_cell_borders(c_left)
    set_cell_borders(c_right)

    lp = c_left.paragraphs[0]
    lr = lp.add_run("터빈 핫섹션 시연 사례 (리스 기체 HL8022)")
    lr.bold = True
    lr.font.size = Pt(9)
    for b_pre, b_txt in [
        ("상황: ", "A320neo 터빈 블레이드 응력 파괴 균열 (FAA 교범 p.418~419)"),
        ("판정: ", "MEL 이연 불가 → 즉시 AOG 확정 (시간당 $15,000 손실 반영)"),
        ("제약 필터링: ", "PartsBase 브로커(8130-3 누락) 반려, Heico PMA(리스사 불허) 반려, 미검증 벤더(이력 누락) 반려"),
        ("최종 제안: ", "이중승인·이력 완비된 AerFin USM Pool($740,300) 도출 및 씰런트 10h 경화 경고"),
    ]:
        bp = c_left.add_paragraph()
        bp.paragraph_format.space_before = Pt(2)
        bp.paragraph_format.space_after = Pt(2)
        r1 = bp.add_run("• " + b_pre)
        r1.bold = True
        r1.font.size = Pt(8.4)
        r2 = bp.add_run(b_txt)
        r2.font.size = Pt(8.4)

    rp = c_right.paragraphs[0]
    rp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if DEMO_PNG.exists():
        rp.add_run().add_picture(str(DEMO_PNG), width=Inches(3.2))
    rcap = c_right.add_paragraph("첨부 인터랙티브 시연 화면 (MRO_Dashboard_Demo.html)")
    rcap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rcap.runs[0].font.size = Pt(7.8)

    # Section IV
    add_section_heading(doc, "Ⅳ. 현장 자문 반영 범위 확정 및 산학 연계 방안")
    for q_title, q_desc in [
        ("1. 대상 범위 명확화: 엔진 부품 중심 Line(운항정비) vs. Shop(OVHL) 이원화", "비계획 비용 비중이 가장 큰 엔진 부품을 중심으로, Line(본사/외지 공항별 AOG 긴급 조달)과 Engine Shop(LLP 계획 장탈 및 30% 비계획 장탈 대응·자체 수리 능력 반영)을 명확히 구분하여 모델링함."),
        ("2. Global Network 기반 Smart Inventory 시뮬레이션", "단일 결함 대응을 넘어, 연간 120엔진 수리(비계획 30%) 시나리오에서 적정 Reorder Level 유지와 Global Pool/Aftermarket 네트워크 활용을 결합하여 재고 유지비와 AOG 손실을 동시 최소화하는 시뮬레이션 포함."),
        ("3. 추가 실무 정합성 검증 포인트", "항공사의 Flight Route·운항시간별 OVHL 주기 변화 및 Support Program(PBH/Pool) 계약 조건을 온톨로지 규칙에 추가 정교화 예정."),
    ]:
        qp = doc.add_paragraph()
        qp.paragraph_format.space_before = Pt(3)
        qp.paragraph_format.space_after = Pt(3)
        r1 = qp.add_run(q_title + "\n")
        r1.bold = True
        r1.font.size = Pt(8.8)
        r2 = qp.add_run(q_desc)
        r2.font.size = Pt(8.6)

    ext_tbl = doc.add_table(rows=1, cols=1)
    ext_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    ec = ext_tbl.cell(0, 0)
    shade_cell(ec, "F8FAFC")
    set_cell_borders(ec)
    ep = ec.paragraphs[0]
    ep.paragraph_format.space_before = Pt(2)
    ep.paragraph_format.space_after = Pt(2)
    er1 = ep.add_run("[향후 계획 및 산학 캡스톤 연계 검토] ")
    er1.bold = True
    er1.font.size = Pt(8.6)
    er2 = ep.add_run(
        "현장 자문 결과를 반영하여 봄학기 MLOps 과정과 연계한 사전 고장 예측 체계를 결합할 예정임. 아울러 2027년 3월 개시되는 시카고대 MS-ADS 산학 캡스톤(4인 팀 · 2개 쿼터 · 1월 27일 제안 마감)은 익명화 샘플 데이터로 실무 솔루션을 구축하는 과정이며, 보안 요구 시 배정 학생 4인에 한해 NDA를 체결하고 교수진 및 교직원은 데이터에 비접근함. 본 과제의 실무 검증 또는 소규모 산학 협력에 관심을 가질 만한 항공·MRO 유관 기관 및 현업 관계자 연계를 요청함."
    )
    er2.font.size = Pt(8.5)

    doc.save(str(OUT_DOCX))
    print(f"Editable Word document generated: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
