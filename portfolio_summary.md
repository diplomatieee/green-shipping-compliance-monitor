# Portfolio Summary

**Project**: Green Shipping Compliance Monitor
**Role applied**: 현대글로비스 2026 채용연계형 인턴십 · 해상 친환경
**Applicant**: 이정은
**Repo**: <https://github.com/diplomatieee/green-shipping-compliance-monitor>

---

## 1. 한 줄 요약

IMO·EU 해운 환경규제의 의무사항을 선박 운항·연료·배출 데이터의 관리 항목으로 전환하는 과정을, 합성 데이터·Python·SQL·Excel·생성형 AI 프롬프트 템플릿으로 end-to-end 구현한 개인 학습 프로젝트입니다.

---

## 2. 직무 이해

해상 친환경 직무는 세 축이 교차하는 업무라고 이해했습니다.

1. IMO MARPOL Annex VI·EU ETS·FuelEU Maritime 등 국제규제 원문을 읽고 의무·예외·제재 구조로 분해하기
2. 그 의무를 선대·항차·연료 단위의 관리 데이터로 옮겨 담기
3. 결과를 실무·경영·투자자가 읽을 수 있는 보고로 재가공하기

법학·정치외교학 배경이 1·3에, Python·SQL·Excel·생성형 AI 학습 경험이 2에 연결되는 구조로 본 프로젝트를 구성했습니다.

---

## 3. 핵심 산출물 (4가지)

| # | 산출물 | 설명 |
|---|---|---|
| 1 | `regulation_to_data_matrix.xlsx` | IMO/EU 주요 규제 8건을 `key_requirement → required_data_field → monitoring_frequency → report_output → human_review_point` 구조의 11개 컬럼으로 매핑한 매트릭스 |
| 2 | `data/` + `src/emissions_analysis.py` + `results/` | PCTC 10척 × 12개월 × 167항차 합성 데이터, 월별 CO₂ 추이·선박 효율 랭킹·항로 리스크 히트맵 3종 시각화 및 요약 엑셀 |
| 3 | `sql/monitoring_queries.sql` + `sql/results/` | 월별 배출량 집계, RANK 기반 선박 랭킹, CASE 기반 High Risk 추출, CTE 기반 EU ETS 시나리오, LAG 기반 월간 효율 변화 등 7종 쿼리 (SQLite 3.40에서 실행 검증) |
| 4 | `prompts/` + `samples/` | 영문 규정을 7개 항목으로 구조화하는 프롬프트 템플릿, Before/After(AI 초벌 → 사람 검토본) 샘플, Human-in-the-loop 검토 체크리스트 |

---

## 4. 직무소개서 요구 역량과의 매핑

- **IMO/EU 환경규제 이해** — 매트릭스의 EEXI·CII·EU ETS·FuelEU Maritime·SEEMP·황함량·ESG 공시·Poseidon Principles 8개 행
- **환경규제 실적 데이터 정리** — 합성 선대 데이터 설계 + 월별·선박별·항로별 집계
- **pandas·Excel·시각화** — groupby, pivot_table, stacked bar, horizontal bar, heatmap, 4시트 요약 엑셀
- **SQL 모니터링 쿼리** — CTE, CASE, RANK/LAG 윈도우 함수, 조건부 집계 (실행 결과 포함)
- **영문 규정·리포트 독해·요약** — 7개 항목 구조화 프롬프트 + Before/After 샘플
- **IT 시스템 데이터 입력·검증** — SQL 데이터 품질 검증 쿼리(결측치, 정합성, CF factor 일치도)
- **생성형 AI 활용 + 의사결정 지원** — 프롬프트 템플릿 + `human_review_point` 컬럼 + 검토 체크리스트

---

## 5. 프로젝트에서 보여드리려는 태도

- **규정 해석을 코드보다 앞에 둔다** — 본 프로젝트의 중심은 Python 스크립트가 아니라 `regulation_to_data_matrix.xlsx` 입니다. 코드는 규정 해석 결과를 재현·검증하는 수단입니다.
- **"한 것"과 "아직 안 한 것"을 구분한다** — 합성 데이터·대리지표·실행 환경 등 본 저장소의 한계를 README와 파일 내부에 명시하고, v2 로드맵으로 공식 CII 산식·FuelEU WtW·EU ETS 비용 시뮬레이터를 분리해 두었습니다.
- **생성형 AI는 속도 도구, 판단은 사람** — 프롬프트 템플릿에 출처·검토 담당자·의심 항목 컬럼을 내장하고, `human_review_point` 컬럼을 별도로 운영합니다.

---

## 6. 한계 (선명하게 적어둡니다)

- 데이터는 실제 현대글로비스 선대가 아닌 합성 데이터입니다.
- `efficiency_index`는 학습용 대리지표이며, 공식 CII 산식·보정계수(cp, Z factor)·등급 경계값과 다릅니다.
- 프롬프트 템플릿의 출력은 초벌 정리 도구이며, 법적 대조·검증을 대체하지 않습니다.
- SQL 쿼리는 SQLite에서 실행 검증했으며, 운영 DB(Oracle, PostgreSQL 등) 배포 시 문법 조정이 필요할 수 있습니다.

---

## 7. 지원서용 요약 문장 (복붙용)

> 해상 친환경 직무를 "규제 해석 → 데이터 전환 → 보고 → 사람 검토" 흐름으로 이해하고, IMO/EU 주요 규제 8건을 데이터 필드로 매핑한 엑셀 매트릭스, PCTC 합성 선대의 Python 시각화, ANSI SQL 모니터링 쿼리, 영문 규정 구조화 요약 프롬프트를 한 저장소로 연결했습니다. 법학·정치외교학 배경의 규정 해석력과 Python·SQL·Excel·생성형 AI 학습 경험이 본 직무에서 어떻게 결합되는지를 구체적 산출물로 보여드리려 했습니다.

---

_이정은 · 2026.04_
