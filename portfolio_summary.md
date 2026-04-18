# Portfolio Summary — green-shipping-compliance-monitor

지원서·면접용 1페이지 요약입니다.

## 한 문장으로

IMO·EU 해운 환경규제의 의무사항을 실제 선대 운영 데이터로 옮겨 담는 사고 흐름을, 합성 데이터와 규제-데이터 매핑 엑셀, SQL 모니터링 쿼리, 생성형 AI 프롬프트 템플릿으로 한 번 구현해본 개인 학습 저장소입니다.

## 만들게 된 배경

현대글로비스 해상 친환경 직무소개서를 여러 번 읽으면서, 이 자리가 친환경 기술 그 자체보다 (1) 국제 규정의 의무·예외·제재 구조를 정확히 해석하고 (2) 이를 선대·항차·연료 단위의 관리 데이터로 옮기고 (3) 그 결과를 실무·경영·투자자가 읽을 수 있는 보고로 재가공하는 흐름에 가까운 업무라고 이해했습니다. 법학·정치외교학 배경이 1번·3번에 자연스럽게 맞닿고, Python·Excel·SQL·AI 학습이 2번을 덮을 수 있다는 걸 혼자 구체적인 산출물로 만들어 보이기 위해 정리한 결과예요.

## 어떤 도구를 썼는가

데이터 처리는 Python 3 의 pandas, 시각화는 matplotlib(stacked bar, horizontal bar, heatmap 각 1장), 문서화는 openpyxl 로 만든 3시트짜리 규제-데이터 매트릭스, 모니터링 쿼리는 ANSI SQL(CTE·CASE·RANK/LAG 윈도우 함수), 생성형 AI 는 영문 규정 구조화 요약용 프롬프트 템플릿과 Human-in-the-loop 체크리스트 설계에 썼습니다.

## 산출물

- 가상 PCTC 10척 × 12개월 = 167 항차의 합성 운항 데이터 (`data/sample_vessel_emissions.csv`). 연료별 CO₂ 환산 계수는 IMO 공개값을 인용.
- 규제-데이터 매핑 엑셀 (`regulation_to_data_matrix.xlsx`). IMO MARPOL Annex VI 관련(EEXI·CII·황함량·SEEMP), EU ETS 해운 편입, FuelEU Maritime, 국내 ESG 공시, Poseidon Principles 등 여덟 건을 "key_requirement → required_data_field → monitoring_frequency → report_output → human_review_point" 의 11개 컬럼으로 구조화.
- 분석 스크립트와 그래프 (`src/emissions_analysis.py`, `results/*.png`, `results/analysis_summary.xlsx`). 월별 CO₂ 배출 추이, 선박별 효율 랭킹, 항로×연료 위험비율 히트맵, 피벗 요약.
- SQL 모니터링 쿼리 (`sql/monitoring_queries.sql`). 월별 배출량, 선박 랭킹, High Risk 항차 추출, EU ETS 시나리오, 데이터 품질 체크, 월간 효율 변화, 항로×연료 위험 비율.
- 영문 규정 요약 프롬프트 템플릿과 적용 데모 (`prompts/`, `samples/`). 규제명·적용대상·시행일·핵심 의무·필요 데이터·예외·후속조치의 7개 항목 구조화. 사람 검토 체크리스트 포함.

## 이 저장소가 보여드리려는 것

법학 기반의 규정 해석(의무·예외·제재 구조 분해), 영문 자료 독해·요약, pandas 로 데이터를 정리하고 시각화까지 돌려보는 end-to-end 흐름, SQL 로 모니터링 규칙을 쿼리화하는 기본 감각, 그리고 생성형 AI 를 "속도 도구" 로 쓰되 법적 판단은 사람이 한다는 원칙을 설계 전반에 일관되게 반영한 태도입니다.

## 미리 말씀드리는 한계

실제 IMO CII/EEXI 공식을 그대로 구현하지 않았고, 대신 "학습용 대리지표" 로 대체했습니다. EU ETS 비용 시뮬레이터와 FuelEU Maritime GHG intensity 모듈은 후속 과제로 남겨뒀어요. `samples/` 의 영문 규정 요약은 프롬프트 템플릿 구조를 보여주는 데모지 법적 요약이 아니라는 점, `sql/monitoring_queries.sql` 은 ANSI SQL 기준으로 작성했지만 특정 DB 엔진에서 실행 검증하지는 않았다는 점도 파일 안에 표시해두었습니다. 이 저장소는 개인 학습의 초벌이고, 실제 컴플라이언스 업무의 법적 책임은 원문과 사람에게 있다는 입장을 지키려고 했습니다.

이 한계들을 README 와 스크립트 주석에 기재해둔 이유는, 환경규제·컴플라이언스 업무에서 가장 먼저 지켜져야 할 덕목이 정확성과 투명성이라고 판단했기 때문입니다.

## 지원서용 3줄

해상 친환경 직무의 핵심을 "규제 해석 → 데이터 전환 → 보고 산출 → 사람 개입 지점 정의" 로 이해하고, IMO/EU 주요 규제 여덟 건을 데이터 필드와 매핑한 엑셀 매트릭스, 가상 PCTC 선대의 Python 시각화, SQL 모니터링 쿼리, 영문 규정 구조화 요약 프롬프트 템플릿을 한 저장소로 구성했습니다. 법학·영어 역량과 데이터·AI 학습 경험이 이 직무에서 어떻게 결합되는지를 구체적인 산출물로 보여드리려고 만든 학습용 포트폴리오입니다. GitHub 링크를 첨부합니다.

---

_이정은 · 2026.04_
