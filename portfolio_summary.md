# Portfolio Summary — green-shipping-compliance-monitor

**지원서·면접용 1페이지 요약**

---

## 한 문장 설명

IMO·EU 해운 환경규제를 실제 선대 운영 데이터 관리 체계로 전환하는 사고 흐름을,
합성 데이터 + 규제-데이터 매핑표 + SQL 모니터링 쿼리 + 생성형 AI 프롬프트 템플릿
+ Python 분석 산출물로 정리한 개인 학습 프로젝트입니다.

## 만들게 된 배경

현대글로비스 해상 친환경 직무소개서를 분석한 결과, 이 직무는 친환경 기술 자체보다
**(1) 복잡한 국제 규정의 의무사항을 정확히 해석하고, (2) 이를 선대·항차·연료 단위의
관리 데이터로 전환하며, (3) 그 결과를 실무진·경영진·투자자가 읽을 수 있는 보고 형태로
재구성하는 역할**이라고 이해했습니다. 법학·정치외교학 전공 배경이 이 흐름의 1·3
단계에 직접 기여할 수 있음을 보이기 위해, Python·Excel·생성형 AI를 학습한 결과를
하나의 결과물로 묶었습니다.

## 사용 도구

- 데이터: Python 3 (pandas)
- 시각화: matplotlib (stacked bar, horizontal bar, heatmap)
- 문서화: Excel (openpyxl — 3개 시트 규제-데이터 매트릭스 + 데이터 사전)
- SQL: ANSI SQL (CTE, CASE WHEN, RANK/LAG 윈도우 함수)
- 생성형 AI: Claude / ChatGPT 활용 가능한 프롬프트 템플릿 설계 + Human-in-the-loop 검증 절차

## 수행 내용 (5가지 산출물)

1. **합성 운항 데이터 (`data/sample_vessel_emissions.csv`)** — PCTC 10척 × 12개월 = 167 항차,
   연료별 CO₂ 환산 계수(IMO 공개값)를 반영.
2. **규제-데이터 매핑표 (`regulation_to_data_matrix.xlsx`)** — IMO MARPOL Annex VI(EEXI·CII·황함량·SEEMP),
   EU ETS 해운 편입, FuelEU Maritime, 국내 ESG 공시, Poseidon Principles 등 8건을
   "key_requirement → required_data_field → monitoring_frequency → report_output → human_review_point"
   형태로 11개 컬럼 구조화.
3. **분석 스크립트 + 시각화 (`src/emissions_analysis.py`, `results/*.png`)** — 월별 배출량 추이,
   선박별 효율 랭킹, 항로×연료 위험비율 히트맵, 피벗 요약 엑셀.
4. **SQL 모니터링 쿼리 (`sql/monitoring_queries.sql`)** — 7종 쿼리(월별 배출·선박 랭킹·High Risk
   항차 추출·EU ETS 시나리오·데이터 품질 검증·월간 효율 변화·항로×연료 위험 비율).
5. **영문 규정 요약 템플릿 + 데모 1건 (`prompts/`, `samples/`)** — 규제명·적용대상·시행일·
   핵심 의무·필요 데이터·예외·후속조치 7개 항목 구조화 프롬프트. Human-in-the-loop 체크리스트 포함.

## 보여주려는 역량

- **법학 기반 규정 해석**: 조문의 의무·예외·제재 구조를 해체하여 데이터 필드로 전환
- **영문 자료 독해·요약**: TOEIC 990·TOEIC Speaking AL 을 영문 규정/리포트 독해에 직접 투입
- **데이터 정리·시각화**: pandas groupby·pivot·시각화까지의 end-to-end 실행
- **SQL 기본 체계**: CTE·CASE·윈도우 함수로 모니터링 규칙을 쿼리로 기술
- **규제 모니터링 업무 이해**: 규정의 본문이 어떤 주기·형태의 산출물로 관리되어야 하는지 설계
- **생성형 AI 책임 있는 활용**: AI 산출물을 초벌로만 쓰고 사람이 최종 검증하는 절차 문서화

## 솔직한 한계 (면접에서 먼저 말할 지점)

- 실제 IMO CII/EEXI 공식은 구현하지 않았고, "학습용 대리지표"로 대체했습니다.
- EU ETS 비용 시뮬레이터·FuelEU GHG intensity 모듈은 후속 과제로 남겨두었습니다.
- `samples/` 의 영문 규정 요약은 프롬프트 템플릿 구조를 보여주는 데모이며, 규정 원문에 대한
  법적 요약이 아닙니다 — 실무에는 원문 대조·담당자 서명이 필수임을 명시했습니다.
- `sql/monitoring_queries.sql` 은 ANSI SQL 기준으로 작성했으며 특정 DB 엔진에 연결해 실행
  검증하지는 않았습니다.
- 본 저장소는 개인 학습 초벌이며, 실제 컴플라이언스 업무의 법적 책임은 원문과 사람에게 있습니다.

이 한계를 숨기지 않고 README 와 각 스크립트 주석에 기재한 이유는, 컴플라이언스·환경규제
업무의 첫 번째 덕목이 **정확성과 투명성**이라고 판단했기 때문입니다.

## 지원서 3줄 요약

> 해상 친환경 직무의 핵심을 "규제 해석 → 데이터 전환 → 보고 산출 → 사람 개입 지점 정의"로
> 이해하고, IMO/EU 주요 규제 8건을 데이터 필드와 매핑한 엑셀 매트릭스(11개 컬럼) + 가상
> PCTC 10척 운항 데이터의 Python 시각화 + SQL 모니터링 쿼리 7종 + 영문 규정 구조화 요약
> 프롬프트 템플릿을 하나의 리포지토리로 구성했습니다. 법학·영어 역량과 데이터·AI 학습
> 경험이 이 직무에서 어떻게 결합될 수 있는지 직접 구현해 보이는 학습용 포트폴리오입니다.
> (GitHub 링크 첨부)

---

_작성자: 이정은 · 2026.04_
