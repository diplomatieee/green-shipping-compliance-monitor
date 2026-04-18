# Green Shipping Compliance Monitor

해운 환경규제의 의무사항을 선박 운항·연료·배출 데이터의 관리 항목으로 전환해 보는 개인 미니 프로젝트입니다.
현대글로비스 해상 친환경 직무의 핵심 업무인 IMO/EU 규제 모니터링, 환경규제 실적 데이터 정리, 보고자료 작성, 생성형 AI 기반 정보수집 지원을 한 흐름으로 구현하는 것이 목표였습니다.

본 저장소의 데이터는 실제 기업 자료가 아닌 합성 데이터(synthetic data)이며, 공식 CII/EEXI 준수 판정 도구가 아닙니다. 규제 요구사항을 데이터 필드·모니터링 로직·시각화 리포트로 전환하는 사고 흐름을 보여주기 위한 학습용 포트폴리오입니다.

---

## 1. 빠르게 보기

시간이 없으시면 아래 세 가지만 보셔도 프로젝트 전체 흐름이 이해됩니다.

1. **[regulation_to_data_matrix.xlsx](./regulation_to_data_matrix.xlsx)** — IMO MEPC 결의문·EU Directive 등 8개 규제를 데이터 필드·모니터링 로직·보고 포맷으로 번역한 매트릭스
2. **[results/](./results/)** — 가상 PCTC 10척 × 12개월 × 167항차 분석 산출물 (CO₂ 추이, 선박 효율 랭킹, 항로 리스크 히트맵, 요약 엑셀)
3. **[portfolio_summary.md](./portfolio_summary.md)** — 지원서 첨부용 1페이지 요약

### 결과물 미리보기

![월별 CO2 배출 추이](./results/monthly_co2_trend.png)

> 합성 데이터 분석에서 관찰된 패턴: LNG 연료 신조선(2022–2024년 건조) 3척은 대부분의 항차에서 Normal 등급으로 분류된 반면, VLSFO 노후선(2011–2015년 건조)은 장거리 항로에서 High Risk 비율이 상승했습니다. 167항차 중 74건이 EU 기항이며, EU ETS 단계적 확대(2024년 40% → 2025년 70% → 2026년 100%)에 따라 EUA 부담이 선대 전체 비용 구조에 즉시 반영되는 형태임을 확인했습니다.

---

## 2. 프로젝트 배경 — Why this project

정치외교학 학부와 법학전문대학원에서 지속가능한 개발, 국제 기후협약, 탄소중립 관련 행정법 쟁점, 국제법을 학습하며 환경규제가 선언적 문구가 아니라 기업의 비용·운항 전략·자본조달 조건·장기 경쟁력에 직접 영향을 미치는 법적 구조라는 점에 관심을 갖게 되었습니다.

해상 친환경 직무소개서를 검토하면서 이 업무가 세 가지 역량의 교차점에 있다고 이해했습니다.

- 국제 해운 환경규제 원문을 읽고 핵심 의무를 구조화하는 **규정 해석 역량**
- 그 의무를 선박·항차·연료·배출 데이터로 옮겨 담는 **데이터 전환 역량**
- 분석 결과를 실무·경영·투자자가 읽을 수 있는 **보고 재가공 역량**

본 프로젝트는 법학·정치외교학 기반의 규정 해석력과 Python·Excel·SQL·생성형 AI 학습 경험을 하나의 파이프라인으로 연결해 본 학습 결과물입니다.

---

## 3. 산출물 구성

네 개의 산출물이 하나의 흐름을 이룹니다.

```
규제 원문 → (1) 규제-데이터 매트릭스 → (2) 합성 데이터 분석 → (3) SQL 모니터링 → (4) AI 요약 + 사람 검토
```

1. **규제-데이터 매핑** — `regulation_to_data_matrix.xlsx`
   IMO MARPOL Annex VI(EEXI·CII·SEEMP·황함량), EU ETS 해운 편입, FuelEU Maritime, 국내 ESG 공시, Poseidon Principles 등 8건의 규제를 `key_requirement → required_data_field → monitoring_frequency → report_output → human_review_point` 구조의 11개 컬럼으로 정리.

2. **합성 운항 데이터 분석** — `data/`, `src/emissions_analysis.py`, `results/`
   PCTC 10척 × 12개월 × 167항차의 합성 데이터를 설계하고, 월별 CO₂ 배출량, 선박별 효율 대리지표 랭킹, 항로×연료 High Risk 비율을 pandas·matplotlib으로 시각화.

3. **SQL 모니터링 쿼리** — `sql/monitoring_queries.sql`
   월별 배출량 집계, 선박 효율 랭킹(RANK), High Risk 항차 추출(CASE), EU ETS 단계 시나리오(CTE), 데이터 품질 검증, 월간 효율 변화(LAG), 항로×연료 히트맵 대응 집계. SQLite 3.40에서 실제 실행한 결과를 `sql/results/`에 포함.

4. **생성형 AI 프롬프트 + Human-in-the-loop** — `prompts/`, `samples/`
   영문 규정·리포트를 `규제명·적용대상·시행일·핵심 의무·필요 데이터·예외·후속조치`의 7개 항목으로 구조화하는 프롬프트, 초벌 출력과 사람이 검토해 수정한 버전의 Before/After 샘플, 사람 검토 체크리스트.

---

## 4. 가장 중요한 산출물 — Regulation-to-Data Matrix

이 프로젝트의 핵심은 Python 코드가 아니라 `regulation_to_data_matrix.xlsx` 입니다.

복잡한 IMO MEPC 결의문과 EU Directive는 그 자체로는 실무 관리 도구가 되지 못합니다. 실무자가 관리할 수 있는 데이터 지표(KPI), 모니터링 주기, 보고 산출물, 담당자가 반드시 검토해야 할 판단 지점으로 번역되어야 비로소 업무 시스템에 올릴 수 있습니다. 이 매트릭스는 규정 조문을 그 번역 단위로 옮겨본 결과물입니다.

```
Regulation / Report
        ↓
Key obligation (규제 조문에서 도출된 의무)
        ↓
Required data field (관리해야 할 데이터 컬럼)
        ↓
Monitoring logic (집계·이상치 검출·경보 규칙)
        ↓
Report output (보고서·대시보드·공시 형식)
        ↓
Human review point (사람이 반드시 개입해야 할 판단 지점)
```

규제 원문 링크는 [`references.md`](./references.md)에 공식 출처로 정리했습니다.

---

## 5. 데이터·방법론 주의사항

포트폴리오 가치 부풀림을 피하기 위해 먼저 적어둡니다.

| 구분 | 내용 |
|---|---|
| 데이터 | 실제 기업 데이터가 아닌 synthetic data입니다. 스키마·분포는 실무 감각을 반영했으나 특정 선사의 실적이 아닙니다. |
| 선대 규모 | PCTC 10척, 12개월, 167개 항차를 가정했습니다. |
| 효율 지표 | `efficiency_index`는 IMO CII의 아이디어만 차용한 학습용 단순 대리지표이며, 공식 CII 산식(cp·Z factor 등 보정계수 포함) 또는 등급 경계값이 아닙니다. |
| EEXI/CII 준수 판정 | 공식 인증 산정 도구가 아닙니다. |
| AI 요약 | 생성형 AI 프롬프트 템플릿은 초벌 정리 도구이며, 실무 적용 시에는 원문 대조와 담당자 서명이 필요합니다. |
| SQL | ANSI SQL 기준으로 작성했고 SQLite에서 실행 검증했습니다. 실제 운영 DB 엔진(Oracle, PostgreSQL 등)에 배포할 때는 문법 조정이 필요할 수 있습니다. |

---

## 6. 폴더 구조

```text
green-shipping-compliance-monitor/
├── README.md                          ← 지금 읽고 계신 문서
├── portfolio_summary.md               ← 지원서 첨부용 1페이지 요약
├── references.md                      ← 규제 원문 공식 출처
├── requirements.txt
├── LICENSE
├── data/
│   ├── sample_vessel_emissions.csv   ← PCTC 10척 × 12개월 × 167 항차
│   └── schema.md                      ← CSV 컬럼 스펙
├── regulation_to_data_matrix.xlsx    ← 규제 ↔ 데이터 필드 매핑 매트릭스
├── src/
│   ├── generate_data.py              ← 합성 데이터 생성
│   ├── build_matrix.py               ← 매핑 엑셀 생성
│   └── emissions_analysis.py         ← pandas 집계 + matplotlib 시각화
├── sql/
│   ├── monitoring_queries.sql        ← 모니터링 SQL 쿼리 7종
│   ├── run_queries.py                 ← SQLite 실행 스크립트
│   └── results/                       ← 실행 결과 CSV
├── prompts/
│   └── ai_regulation_summary_prompt.md  ← 영문 규정 요약 프롬프트 템플릿
├── samples/
│   ├── regulation_summary_example.md   ← 프롬프트 적용 데모
│   └── before_after_review.md          ← AI 초벌 vs 사람 검토본 비교
└── results/
    ├── monthly_co2_trend.png
    ├── vessel_efficiency_ranking.png
    ├── route_risk_heatmap.png
    └── analysis_summary.xlsx           ← overview / by_fuel / by_vessel / by_route / insight
```

---

## 7. 직무소개서 요구 역량과의 매핑

| 현대글로비스 해상 친환경 직무 요구 역량 | 본 저장소에서 대응되는 산출물 |
| --- | --- |
| IMO/EU 해운 환경규제 개념·용어 이해 | `regulation_to_data_matrix.xlsx` — EEXI·CII·EU ETS·FuelEU Maritime 등 8건 정리 |
| 온실가스 배출·탄소중립·ESG 이해 | 위 매트릭스의 ESG 공시·Scope 1/3·Poseidon Principles 행 |
| EEXI/CII 및 연료유 종류 기초 | VLSFO/MGO/LNG 3종 연료를 합성 데이터에 반영, 연료별 CF factor 시각화 |
| 해운 운항·항해 관련 기초 용어 | PCTC·DWT·voyage·bunker·EU port call 등 실제 용어로 스키마 설계 |
| 대체연료 특성 | 선령·연료별 효율 차이 관찰 → [vessel_efficiency_ranking.png](./results/vessel_efficiency_ranking.png) |
| 영문 규정·리포트 독해·요약 | `prompts/ai_regulation_summary_prompt.md` + Before/After 샘플 |
| 데이터·통계 해석 | `src/emissions_analysis.py` + `results/analysis_summary.xlsx` |
| 자료 조사·정리·요약 | 매트릭스 + 규정 요약 템플릿 + `references.md` 원문 출처 관리 |
| pandas 함수·피벗·필터·시각화 | groupby, pivot_table, stacked bar, horizontal bar, heatmap → [route_risk_heatmap.png](./results/route_risk_heatmap.png) |
| SQL 모니터링 쿼리 설계 | CTE, CASE, RANK/LAG 윈도우 함수, 조건부 집계 (실행 결과 포함) |
| 생성형 AI 활용 + 의사결정 지원 | 프롬프트 템플릿 + Human-in-the-loop 체크리스트 + `human_review_point` 컬럼 |
| IT 시스템 데이터 입력·검증 | SQL 데이터 품질 검증 쿼리 (결측치·정합성·CF factor 일치도) |

---

## 8. 기술 스택

- **언어·라이브러리**: Python 3.10+, pandas, matplotlib, openpyxl
- **SQL**: CTE, CASE, RANK·LAG 윈도우 함수, 조건부 집계 (SQLite 3.40 실행 검증)
- **생성형 AI**: 프롬프트 템플릿 설계, 구조화 출력 강제, Human-in-the-loop 체크리스트
- **문서·시각화**: Markdown, matplotlib (색상 접근성 고려한 팔레트)

---

## 9. 실행 방법

Python 3.10 이상을 권장합니다.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python src/generate_data.py        # 합성 데이터 CSV 생성
python src/build_matrix.py         # 매핑 엑셀 생성
python src/emissions_analysis.py   # PNG 3장 + analysis_summary.xlsx 생성
python sql/run_queries.py          # SQLite에 CSV 로드 후 7개 쿼리 실행
```

---

## 10. 다음 단계 (v2 로드맵)

학습 프로젝트로 시작했고, 아래 세 가지는 현업에서 다루는 실제 난제와 맞닿아 있어 입사 후 실무 경험을 쌓으며 단계적으로 확장할 계획입니다.

1. **IMO CII 공식 정식 구현** — 보정계수(cp, Z factor)를 반영한 공식 등급 산출
2. **FuelEU Maritime WtW 관점 확장** — 현재 Tank-to-Wake 중심인 스키마에 Well-to-Wake GHG intensity 반영
3. **EU ETS 비용 시뮬레이터** — EUA 가격·연료가격·환율을 결합한 항차별 비용 추정 모델

환경규제·컴플라이언스 업무에서 "한 것"과 "아직 안 한 것"을 정확히 구분해 기록하는 태도 자체가 중요하다고 판단해, 이 섹션을 README에 남겨둡니다.

---

## 11. 본 프로젝트가 보여주려는 것

> 규정의 문장을 읽고 끝내는 것이 아니라, 그 문장을 관리해야 할 데이터 필드와 검증 로직, 보고자료 구조로 전환해야 한다.

법학·정치외교학 배경의 규정 해석력을 Python·SQL·Excel·생성형 AI 학습 경험과 연결해, 해상 친환경 직무가 요구하는 "규제 → 데이터 → 보고 → 사람 검토" 흐름을 한 저장소로 구현한 결과물입니다. 공식 인증 도구 수준은 아니지만, 직무에서 필요한 사고 흐름을 구체적 산출물로 제시하는 것이 본 저장소의 목적입니다.

---

_작성: 이정은 · 2026.04_
