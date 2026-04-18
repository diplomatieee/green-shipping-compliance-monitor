# green-shipping-compliance-monitor

**해운 환경규제를 데이터 관리 체계로 전환하는 개인 학습 프로젝트**

> 현대글로비스 2026 채용연계형 인턴십 **해상 친환경 직무** 지원 포트폴리오로,
> 법학·정치외교학 전공 배경에 Python·Excel·SQL·생성형 AI 활용 역량을 결합하여
> "규정 → 데이터 필드 → 모니터링 산출물 → 사람이 개입해야 할 지점"의 사고 흐름을
> 한 개의 리포지토리에 정리한 학습 산출물입니다.

---

## 이 프로젝트가 "아닌" 것

과장된 포트폴리오는 면접에서 쉽게 드러나기에, **이 저장소에는 실제 검증되지
않은 수치(정확도 x%·시간단축 y%)를 기재하지 않습니다.** 아래 네 가지 원칙을
지켰습니다.

1. 모든 선박·항차 데이터는 **합성 데이터(synthetic data)** 입니다. 실제 선사 데이터가 아닙니다.
2. `efficiency_index` 컬럼은 IMO CII 공식의 기본 구조를 참고한 **학습용 대리지표**이며,
   실제 IMO MEPC 결의문에 규정된 CII 공식·등급 경계값과 동일하지 않습니다.
3. AI 규정 요약은 **프롬프트 템플릿의 구조를 보여주는 데모 1건**이며, 실제 규정의
   법적 요약이 아닙니다. 실무 적용 시에는 원문 대조와 담당자 서명 검토가 필수임을
   Human-in-the-loop 체크리스트로 명시했고, "자동화 시스템"이나 "정확도 n%"
   같은 표현은 저장소 어디에도 사용하지 않습니다.
4. 본 저장소는 **학습용 초벌**입니다. 실제 컴플라이언스 업무의 법적 책임은
   원문과 그 해석자(사람)에게 있습니다.

---

## 프로젝트 구성

```
green-shipping-compliance-monitor/
├── README.md                       ← 이 문서
├── portfolio_summary.md            ← 지원서·면접용 1페이지 요약
├── cover_letter_drafts.md          ← 자기소개서·면접 Q&A 초안
├── requirements.txt
├── data/
│   └── sample_vessel_emissions.csv ← 가상 PCTC 10척 × 12개월 운항 데이터
├── regulation_to_data_matrix.xlsx  ← 규제 요건 ↔ 데이터 필드 매핑표 (3시트 / 11개 컬럼)
├── src/
│   ├── generate_data.py            ← 합성 데이터 생성기
│   ├── build_matrix.py             ← 규제-데이터 매트릭스 엑셀 생성기
│   └── emissions_analysis.py       ← pandas 집계 + matplotlib 그래프 3종 + 요약xlsx
├── sql/
│   └── monitoring_queries.sql      ← 모니터링용 SQL 쿼리 7종 (CTE / CASE / 윈도우 함수)
├── prompts/
│   └── ai_regulation_summary_prompt.md  ← 영문 규정 구조화 요약용 프롬프트 템플릿
├── samples/
│   └── regulation_summary_example.md    ← 위 템플릿의 구조를 보여주는 적용 데모 1건
└── results/
    ├── monthly_co2_trend.png
    ├── vessel_efficiency_ranking.png
    ├── route_risk_heatmap.png
    └── analysis_summary.xlsx
```

---

## 해상 친환경 직무 JD와의 연결

현대글로비스 해상 친환경 직무 소개서에 기재된 요구 역량과 본 프로젝트의 대응 관계입니다.

| 직무소개서의 요구 역량                                                    | 본 저장소에서의 대응                                                               |
| ------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| IMO/EU 주요 해운 환경규제 개념·용어 기본 이해                             | `regulation_to_data_matrix.xlsx` / EEXI, CII, EU ETS, FuelEU 등 8건 규제 정리         |
| 온실가스 배출·탄소중립·ESG 기본 개념 이해                                 | `regulation_to_data_matrix.xlsx` 의 ESG 공시, Scope 1/3, Poseidon Principles 항목      |
| 선박 에너지효율 지표(EEXI/CII) 및 연료유 종류 기초 이해                   | EEXI/CII 규제 요구 의무 정리 + VLSFO/MGO/LNG 연료별 CF factor 및 효율지표 시각화        |
| 해운업 및 선박 운항/항해 기본 용어와 프로세스 이해                        | PCTC/DWT/voyage/bunker 등 실제 용어를 데이터 스키마·문서에 일관되게 사용               |
| 대체 연료 특성 이해                                                       | 합성 데이터에 VLSFO/MGO/LNG 3종 연료 반영, 선령별·연료별 효율 차이 시각화로 관찰       |
| 친환경 선박 기술 및 시장 트렌드                                            | README·`portfolio_summary.md` 에 에너지절감장치(ESD)·대체연료·선박금융 3축 맥락 정리   |
| 영문 규정/리포트 자료 독해 및 요약 능력                                    | `prompts/ai_regulation_summary_prompt.md` + `samples/regulation_summary_example.md` 데모  |
| 데이터/통계 자료 해석 기반 핵심 포인트 도출 기초 역량                     | `emissions_analysis.py` + `results/analysis_summary.xlsx` + 3종 그래프                 |
| 자료 조사·정리(보고서/기사/규정) 및 핵심 요약                             | 규제 매트릭스 + 규정 요약 템플릿 = 조사·정리·요약의 end-to-end 흐름                    |
| 데이터 정리/분석(함수·피벗·필터) 및 시각화(그래프)                         | pandas groupby/pivot_table, matplotlib stacked-bar·barh·heatmap 3종 + SQL 집계 쿼리   |
| 대외 자료 검색·수집 기반 보고서 작성 지원                                  | IMO/EU 출처를 `source_reference` 컬럼과 README에 명시적으로 인용                      |
| 해운 운항/항해 관련 기초 지식 기반 관련 IT 시스템 개선 지원               | "규제 → 데이터 스키마 확장 필요 항목" 을 샘플 요약의 시사점에서 식별                    |
| 생성형 AI 도구를 활용한 정보 수집 기반 의사결정 지원                       | `prompts/ai_regulation_summary_prompt.md` + Human-in-the-loop 검증 절차 + `human_review_point` 컬럼 |

---

## 실행 방법

### 환경

```bash
python --version   # 3.10 이상 권장
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 전체 재생성 (CSV → Excel → 분석 PNG/Excel)

```bash
python src/generate_data.py       # data/sample_vessel_emissions.csv 생성
python src/build_matrix.py        # regulation_to_data_matrix.xlsx 생성
python src/emissions_analysis.py  # results/ 하위 PNG 3장 + analysis_summary.xlsx 생성
```

### SQL 쿼리 (선택)

`sql/monitoring_queries.sql` 는 `sample_vessel_emissions.csv` 를 관계형 DB 에 적재했을
때를 가정한 7종의 모니터링 쿼리(월별 배출량, 선박 랭킹, High Risk 항차 추출, EU ETS
시나리오, 데이터 품질 체크, 월간 효율 변화, 항로×연료 위험 비율)를 포함합니다.
CTE·CASE WHEN·윈도우 함수(RANK, LAG) 패턴 예시이며, 특정 DB 엔진에 연결해 실행
검증한 결과는 아닙니다.

---

## 핵심 관찰 (합성 데이터 기준)

본 데이터셋에서 다음 패턴이 관찰되었습니다. **합성 데이터의 설계 가정을 반영한
결과이므로 실제 현대글로비스 선대의 특성을 의미하지 않습니다.**

- LNG 연료·신조선(2022~2024년 건조) 3척은 모든 항차에서 `Normal` 플래그 — 단위 거리·톤수당 CO₂ 배출이 낮은 구간.
- VLSFO·노후선(2011~2015년 건조) 은 항로에 따라 33~70% 항차에서 `High Risk` — 선령과 연료가 효율에 미치는 영향이 시각적으로 드러남.
- 전체 167 항차 중 74건이 EU 기항 — EU ETS 단계적 확대 시 선대 전체 EUA 부담 관리가 주요 의제가 될 구조.

이러한 관찰은 `analysis_summary.xlsx` 의 `by_vessel`, `by_route`, `by_fuel` 시트에서
정량적으로 확인할 수 있습니다.

---

## 한계와 다음 단계

- **실제 CII/EEXI 공식 미구현**: 학습용 대리지표로 대체. IMO MEPC 공식을 원문 그대로 구현하려면
  보정계수(cp, Z factor 등)를 정확히 반영해야 하며, 이는 본 프로젝트의 범위를 넘어서는 후속 과제입니다.
- **EU ETS 비용 시뮬레이션 부재**: 연료·EUA 가격·적용비율을 결합한 시뮬레이터는 후속 단계에서 추가 예정.
- **FuelEU Maritime GHG intensity 미반영**: 연료별 WtW 계수를 별도로 관리해야 하며, 현재 스키마는 Scope 1(TtW) 관점만 다룹니다.
- **AI 규정 요약 데모의 법적 유효성 없음**: `samples/` 의 문서는 프롬프트 템플릿 구조를 보여주는
  데모이며, 규정 원문에 대한 법적 요약이 아닙니다. 실제 업무 적용에는 원문 대조·담당자 서명·
  변경이력 관리가 필수이며, 본 저장소는 그 필요성을 `human_review_point` 컬럼으로 명시합니다.
- **Human review 프로세스의 외부화**: 현재는 AI 프롬프트 템플릿과 체크리스트로 문서화되어 있으나, 실제 환경에서는
  워크플로우 도구(예: 담당자 승인 기록, 변경이력 추적)로 확장되어야 합니다.
- **SQL 실행 환경 미검증**: `sql/monitoring_queries.sql` 는 ANSI SQL 기준으로 작성했으나 특정 DB 엔진에
  연결해 실행한 결과를 검증하지 않았습니다. 실제 환경에서는 엔진별 함수 문법 차이를 반영해야 합니다.

이 한계들은 면접에서 직접 설명할 수 있도록 의식적으로 기록했습니다.

---

## 학습 메모

- 해상 친환경 직무는 "친환경 기술에 대한 선의"가 아니라, **규제 리스크 관리 + 자본/금융 조건
  정렬 + 화주 요구 대응** 이라는 세 축의 교차점에 있는 업무임을 확인했습니다.
- 법학 전공의 강점은 "규정의 의무·예외·제재 구조를 해체하여 데이터 필드로 전환하는 과정"에서
  자연스럽게 발휘된다는 점을 이 프로젝트를 통해 구체화했습니다.
- 생성형 AI는 요약 초벌 생성까지만 책임지고, 법적 판단은 사람이 한다는 원칙이 본 프로젝트의
  설계 전반에 일관되게 반영되어 있습니다.

---

_작성자: 이정은 · 2026.04 · 학습용 포트폴리오_
