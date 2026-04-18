"""
build_matrix.py
---------------
`regulation_to_data_matrix.xlsx` 를 생성합니다. 이 매트릭스가 본 저장소의
핵심 산출물이며, Python 분석·SQL 쿼리는 모두 이 매트릭스의 컬럼 정의를
참조해 설계되었습니다.

매트릭스가 하는 일
-------------------
규정 원문 → 실무자가 관리할 수 있는 데이터 필드·모니터링 주기·보고 산출물·
사람 검토 지점으로 '번역'합니다. 법조문 한 줄이 기업 시스템에서 어떤
컬럼으로 앉아야 하는지, 어느 시점에 담당자가 결재해야 하는지를 하나의
표로 정리하는 작업입니다.

수록 범위
---------
- IMO MARPOL Annex VI (EEXI / CII / SEEMP Part III / Sulphur 0.5%)
- EU ETS 해운 편입 (Directive 2023/959)
- FuelEU Maritime (Regulation 2023/1805)
- 국내 ESG 공시 가이드라인
- Poseidon Principles (선박금융)

한계
----
본 매트릭스는 공개 자료를 참고한 학습용 요약이며, 실제 기업 컴플라이언스
프로그램은 내부통제·자문·심사가 결합된 훨씬 상세한 체계로 운영됩니다.
본 파일은 그 출발점에 해당하는 사고 흐름의 골격을 보여줍니다.
"""

from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT = Path(__file__).resolve().parent.parent / "regulation_to_data_matrix.xlsx"

HEADER_FILL = PatternFill("solid", start_color="1F3A5F")
HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF", size=11)
BODY_FONT = Font(name="Arial", size=10)
WRAP = Alignment(wrap_text=True, vertical="top")
THIN = Side(style="thin", color="CCCCCC")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
ALT_FILL = PatternFill("solid", start_color="F2F5FA")


def style_header(ws, ncols):
    for col in range(1, ncols + 1):
        cell = ws.cell(row=1, column=col)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = BORDER


def style_body(ws, start_row, end_row, ncols):
    for r in range(start_row, end_row + 1):
        for c in range(1, ncols + 1):
            cell = ws.cell(row=r, column=c)
            cell.font = BODY_FONT
            cell.alignment = WRAP
            cell.border = BORDER
            if r % 2 == 0:
                cell.fill = ALT_FILL


def set_col_widths(ws, widths):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def sheet_regulation_tracker(wb):
    ws = wb.create_sheet("regulation_tracker")
    headers = [
        "regulation_area",
        "regulation_name",
        "effective_from",
        "key_requirement",
        "related_metric",
        "required_data_field (CSV column)",
        "possible_risk",
        "monitoring_frequency",
        "report_output",
        "source_reference",
        "human_review_point",
    ]
    ws.append(headers)

    rows = [
        [
            "IMO / GHG",
            "MARPOL Annex VI, MEPC.328(76) — EEXI",
            "2023-01-01",
            "기존선(400GT 이상)에 대해 설계 기반 에너지효율지수(EEXI) 산정·증서 보유 의무",
            "Attained EEXI ≤ Required EEXI",
            "vessel_id, built_year, dwt, main_fuel, engine_power",
            "EEXI 초과 선박 운항 제한 → 출항 지연/감속운항 강제",
            "신조/개조 시점 + 연 1회 확인",
            "선박별 EEXI 적합성 레지스터, 비적합 선박 조치계획표",
            "IMO MEPC.328(76) Resolution",
            "(1) EEXI 대체수단(EPL/ShaPoLi 등) 적용 여부 판단, (2) 공식 증서와 내부 레지스터 간 일치 여부 확인",
        ],
        [
            "IMO / GHG",
            "MARPOL Annex VI, MEPC.354(78) — CII",
            "2023-01-01",
            "5,000GT 이상 선박 연간 운항 탄소집약도(CII) 산정 및 A~E 등급 판정. D 3년 또는 E 1년 시 시정계획 제출",
            "Attained CII vs. Required CII / Rating(A-E)",
            "vessel_id, dwt, voyage_date, distance_nm, fuel_consumption_mt, cf_factor",
            "D/E 등급 누적 시 SEEMP Part III 시정조치 제출 의무 → 운항 제약",
            "월별 집계 + 연 1회 공식 보고",
            "선박별 월별 CII 트렌드, D/E 후보 선박 경고 리스트",
            "IMO MEPC.354(78) Resolution",
            "보정계수(cp, Z factor) 해석·연도별 감축률 적용 방식 확정 시점에서 담당자 서명 필요",
        ],
        [
            "EU / 탄소시장",
            "EU ETS — Maritime Inclusion (Directive 2023/959)",
            "2024-01-01 (단계적)",
            "EU 기항(EEA 포함) 5,000GT 이상 선박의 CO2 배출량 제출 및 배출권(EUA) 상환",
            "Verified CO2 emissions × 적용비율(2024:40%, 2025:70%, 2026~:100%)",
            "voyage_id, eu_port_call, co2_emission_mt, voyage_date",
            "EUA 상환 의무 불이행 시 벌금 + 항만 입항 제한 가능성",
            "분기 단위 누적 + 연 1회 MRV 보고",
            "EU ETS 예상 비용 시뮬레이션표, 항차별 EUA 부담액 리포트",
            "EU Directive 2023/959 (amending 2003/87/EC)",
            "EU 기항 정의(EEA 기항·정박·환적 포함범위) 판정, EUA 조달·상환 절차 승인은 법무·재무 검토 필수",
        ],
        [
            "EU / 연료 전환",
            "FuelEU Maritime (Regulation 2023/1805)",
            "2025-01-01",
            "EU 기항 선박이 사용하는 연료의 연평균 GHG 집약도 상한(g CO2eq/MJ) 준수",
            "GHG intensity of energy used on board",
            "fuel_type, fuel_consumption_mt, lcv, wtw_factor (연료별)",
            "상한 초과 시 penalty × 초과량, 개선계획 의무화",
            "연 1회 Verification, 내부적으로 항차별 추적 권장",
            "연료믹스 시나리오별 준수율 테이블, 대체연료 도입 비교안",
            "EU Regulation 2023/1805",
            "연료별 WtW 계수 출처 확정 및 pooling 옵션 선택은 기술·상업부서 합의 후 담당자 승인",
        ],
        [
            "IMO / 대기오염",
            "MARPOL Annex VI Reg.14 — Sulphur 0.5%",
            "2020-01-01",
            "전 세계 해역에서 사용 연료유 황함량 0.5% 이하 (SECA 구역은 0.1%)",
            "Fuel sulphur content (mass %)",
            "fuel_type, bunker_delivery_note_sulphur",
            "황함량 초과 연료 사용 시 억류·벌금, 스크러버 미장착 시 VLSFO·MGO 강제",
            "매 급유(bunkering)마다 BDN 확인",
            "BDN 로그, SECA 구역 진입 시 연료 전환 기록",
            "IMO MARPOL Annex VI Regulation 14",
            "FONAR 제출 상황(적합 연료 미확보) 및 대체수단(스크러버) 승인 적합성은 법무 검토 필수",
        ],
        [
            "국내 / ESG 공시",
            "ESG 정보 공시 (지속가능경영보고서 가이드라인)",
            "단계적 의무화(예정)",
            "기업의 Scope 1~3 온실가스 배출량 및 감축 목표 공시",
            "tCO2eq (Scope 1 직접, Scope 3 운송 포함)",
            "co2_emission_mt (Scope 1), 화주 공급망 Scope 3 연결",
            "공시 누락·허위 시 평판 리스크 + 투자자 이탈 + 자본비용 상승",
            "분기별 집계, 연 1회 공시",
            "Scope 1/3 연간 보고표, 감축 로드맵 대비 실적",
            "K-ESG 가이드라인, ISSB S2",
            "공시 문구(미래 전망·감축 목표 표현)는 법무·IR 검토, Scope 3 경계 정의는 회계·감사와 합의",
        ],
        [
            "금융 / 선박금융",
            "Poseidon Principles",
            "2019-06 (가입 은행 기준)",
            "가입 은행의 선박금융 포트폴리오가 IMO 감축 궤적과 정렬되도록 연간 평가",
            "Climate Alignment Score (vs. trajectory)",
            "vessel_id, co2_emission_mt, dwt, distance_nm (AER 산정)",
            "미정렬 포트폴리오는 금융 조달 비용 상승·대출 제한",
            "연 1회 보고",
            "선대 AER 궤적 그래프, 포트폴리오 정렬도 지표",
            "Poseidon Principles (2019~)",
            "가입 은행에 제출하는 AER 산정 로직과 데이터 범위 확정은 재무·선대관리부서의 공동 서명 필요",
        ],
        [
            "기타 / 에너지효율",
            "SEEMP Part III (강화된 에너지효율관리계획)",
            "2023-01-01",
            "5,000GT 이상 선박에 대해 CII 달성 계획 포함한 SEEMP 비치 의무",
            "CII 목표 대비 실적, 개선조치 추적",
            "vessel_id, voyage 단위 CII 구성요소 전체",
            "SEEMP 미비 시 결함지적, 항만국 통제(PSC) 조치 대상",
            "연 1회 문서 갱신, 상시 이행 모니터링",
            "선박별 SEEMP 이행표, 개선조치 진도표",
            "IMO MEPC.346(78)",
            "SEEMP 개정 시점, 개선조치(연료 교체·ESD 도입 등) 채택 여부 판단은 기술·운항부서 결재 필요",
        ],
    ]

    for row in rows:
        ws.append(row)

    style_header(ws, len(headers))
    style_body(ws, 2, len(rows) + 1, len(headers))
    set_col_widths(ws, [14, 34, 14, 42, 28, 32, 36, 18, 32, 28, 40])
    ws.row_dimensions[1].height = 42
    for r in range(2, len(rows) + 2):
        ws.row_dimensions[r].height = 110
    ws.freeze_panes = "A2"


def sheet_data_dictionary(wb):
    ws = wb.create_sheet("data_dictionary")
    headers = ["column_name", "type", "description", "validation_rule", "source"]
    ws.append(headers)
    rows = [
        ["vessel_id", "str", "선박 고유 식별자 (가상)", "비어있지 않음 / 선박 마스터에 존재", "자체 합성"],
        ["vessel_name", "str", "선박명 (가상)", "비어있지 않음", "자체 합성"],
        ["vessel_type", "str", "선종. 본 데이터셋은 PCTC(자동차운반선)만 포함", "고정값 'PCTC'", "자체 합성"],
        ["built_year", "int", "선박 건조 연도", "1990 ≤ x ≤ 2026", "자체 합성"],
        ["dwt", "int", "Deadweight Tonnage (재화중량톤수)", "15,000 ≤ x ≤ 30,000", "자체 합성"],
        ["voyage_id", "str", "항차 고유 식별자", "{vessel_id}-YYYY-MM-NN 패턴", "자체 합성"],
        ["voyage_date", "date", "항차 개시일 (ISO 8601)", "유효한 날짜", "자체 합성"],
        ["route", "str", "출발항-도착항 문자열", "마스터 테이블에 존재", "자체 합성"],
        ["distance_nm", "int", "항해 거리 (Nautical Mile)", "> 0", "자체 합성 (실거리 근사)"],
        ["fuel_type", "str", "사용 연료종류", "VLSFO / MGO / LNG 중 하나", "자체 합성"],
        ["fuel_consumption_mt", "float", "연료 소비량 (Metric Ton)", "> 0", "자체 합성 (단위거리당 소모율 × 거리)"],
        ["co2_emission_mt", "float", "CO2 배출량 (Metric Ton)", "= fuel_consumption_mt × cf_factor_used", "자체 합성 (IMO CF factor 적용)"],
        ["cf_factor_used", "float", "연료별 CO2 환산 계수", "IMO MEPC.364(79) Annex 1 공개값", "IMO (공개값 인용)"],
        ["efficiency_index", "float", "CO2/(DWT×distance)×1e6 로 산정한 학습용 대리지표", "> 0", "자체 산출 (실제 CII 공식과 상이)"],
        ["eu_port_call", "bool", "EU 기항 여부. EU ETS 적용 대상 식별에 사용", "True/False", "자체 합성 (항로 마스터에 사전 지정)"],
        ["regulation_flag", "str", "학습용 관리 플래그 (Normal / Attention / High Risk)", "efficiency_index 임계값 기반", "자체 정의 (실제 IMO 등급 경계 아님)"],
    ]
    for row in rows:
        ws.append(row)
    style_header(ws, len(headers))
    style_body(ws, 2, len(rows) + 1, len(headers))
    set_col_widths(ws, [26, 10, 44, 36, 28])
    ws.row_dimensions[1].height = 30
    for r in range(2, len(rows) + 2):
        ws.row_dimensions[r].height = 40
    ws.freeze_panes = "A2"


def sheet_readme(wb):
    ws = wb.create_sheet("README", 0)
    ws["A1"] = "regulation_to_data_matrix.xlsx — 안내"
    ws["A1"].font = Font(name="Arial", bold=True, size=14, color="1F3A5F")

    text = [
        "",
        "[목적]",
        "  본 파일은 해상 환경규제(IMO/EU/ESG/선박금융 등)의 요구사항을,",
        "  실무에서 관리해야 할 '데이터 필드'와 '보고 산출물'로 전환하는 사고 과정을",
        "  법학적 관점에서 정리한 학습용 문서입니다.",
        "",
        "[핵심 로직]",
        "  규정의 문장(의무·임계값·예외) → 필요한 데이터 항목 → 모니터링 주기 → 산출물",
        "  이 네 단계로 단순화하여, 현장 실무자가 어떤 데이터를 수집·유지해야 하는지",
        "  한 눈에 확인할 수 있도록 설계했습니다.",
        "",
        "[수록 범위]",
        "  · IMO MARPOL Annex VI (EEXI, CII, SEEMP Part III, 황함량 규정)",
        "  · EU ETS 해운 편입(Directive 2023/959)",
        "  · FuelEU Maritime (Regulation 2023/1805)",
        "  · 국내 ESG 공시 관련 가이드라인",
        "  · Poseidon Principles (선박금융)",
        "",
        "[한계와 투명성]",
        "  · 각 규제의 정리 내용은 공개 자료에 기반한 학습용 요약이며, 원문과",
        "    완전히 동일한 법적 효력을 갖지 않습니다.",
        "  · 실제 컴플라이언스 프로그램은 내부통제·자문·심사 절차가 결합된",
        "    훨씬 상세한 체계로 운영되며, 본 매트릭스는 그 출발점에 해당합니다.",
        "  · 연결된 sample_vessel_emissions.csv 의 efficiency_index 는 실제 IMO CII",
        "    공식과 동일하지 않은 '학습용 대리지표'임을 별도 시트에 명시했습니다.",
        "",
        "[시트 구성]",
        "  1) README          : 본 안내",
        "  2) regulation_tracker : 규제별 요구사항 ↔ 데이터 필드 매핑표",
        "                           (11번째 컬럼 human_review_point 는",
        "                            사람이 반드시 개입해야 할 판단 지점을 기록)",
        "  3) data_dictionary : 연결 CSV 각 컬럼의 정의·검증규칙·출처",
    ]
    for i, line in enumerate(text, start=2):
        cell = ws.cell(row=i, column=1, value=line)
        cell.font = Font(name="Arial", size=11)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 95


def main():
    wb = Workbook()
    # 기본 시트 제거
    default = wb.active
    wb.remove(default)
    sheet_readme(wb)
    sheet_regulation_tracker(wb)
    sheet_data_dictionary(wb)
    wb.save(OUT)
    print(f"[build_matrix] 저장 완료: {OUT}")


if __name__ == "__main__":
    main()
