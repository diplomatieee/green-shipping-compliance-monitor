# green-shipping-compliance-monitor

현대글로비스 2026 채용연계형 인턴십 **해상 친환경 직무** 지원 포트폴리오로 만든 저장소입니다.

법학·정치외교학을 공부하면서 환경규제와 국제환경협약을 다뤘고, 최근 1년 동안은 Python·Excel·생성형 AI 관련 수료증을 몇 개 챙겼습니다. 이 두 갈래가 해상 친환경 업무로 어떻게 만나는지를 현대글로비스 직무소개서 기준으로 한 번 직접 그려본 게 여기 있는 자료들이에요.

## 먼저 솔직히 적어두는 것

포트폴리오에 과장이 섞이면 면접에서 바로 드러난다고 생각해서, 여기에는 "정확도 몇 %", "시간 몇 % 단축" 같은 문구를 한 줄도 넣지 않았습니다. 대신 숨기면 안 되는 것들을 위에 적어둡니다.

선박·항차 데이터는 전부 제가 직접 생성한 가상 데이터입니다. 진짜 현대글로비스 선대 데이터가 아니고, 그렇게 쓸 수 있는 권한도 없어요. `efficiency_index` 라는 컬럼을 하나 만들어뒀는데, IMO CII 의 아이디어만 빌려서 학습용으로 단순화한 대리지표이지 실제 CII 공식·등급 경계값과 같지 않습니다. 실제 공식은 보정계수(cp, Z factor 등)를 제대로 반영해야 하고, 거기까지 가는 건 이 프로젝트 범위를 넘어서서 생략했습니다.

`samples/` 아래 영문 규정 요약은 프롬프트 템플릿이 어떤 모양의 초벌 결과를 만들어내는지 보여주는 데모 1건입니다. 제가 규정 원문을 법적으로 대조·검증한 요약이 아니에요. 실제 업무에 적용할 때는 원문 확인과 담당자 서명이 필수라는 점은 파일 안에 반복해서 써뒀습니다.

요약하면, 이 저장소는 "학습용 초벌" 이상으로 포장할 생각이 없습니다.

## 왜 이렇게 만들었나

직무소개서를 여러 번 읽으면서, 해상 친환경 자리가 요구하는 감각이 대략 세 축이 겹치는 지점이라고 이해했어요. 첫째 IMO·EU 중심의 국제규제를 원문·관보 수준에서 읽고 의무사항으로 분해하기, 둘째 그 의무를 선대·항차·연료 단위의 관리 데이터로 옮겨 담기, 셋째 결과를 실무·경영·투자자가 읽을 수 있는 보고로 재가공하기.

법학·정치외교학이 도움 되는 건 첫째·셋째고, Python·Excel·SQL·AI 학습이 도움 되는 건 둘째라고 봤습니다. 저 두 갈래를 같이 돌려본 사람이 이 직무를 이렇게 시작할 것 같다는 흉내를, 가능한 범위 안에서 구체적인 산출물로 만들어 본 게 이 저장소예요.

## 폴더 안에 뭐가 있는가

구조는 복잡하지 않아서 파일명만 훑어보셔도 감이 옵니다.

```
green-shipping-compliance-monitor/
├── README.md                       ← 지금 읽고 계신 문서
├── portfolio_summary.md            ← 1페이지 요약 (지원서 첨부용)
├── cover_letter_drafts.md          ← 자소서·면접 답변 초안
├── requirements.txt
├── data/
│   └── sample_vessel_emissions.csv      ← 가상 PCTC 10척 × 12개월, 167 항차
├── regulation_to_data_matrix.xlsx       ← 규제 ↔ 데이터 필드 매핑 엑셀
├── src/
│   ├── generate_data.py                 ← 합성 데이터 생성
│   ├── build_matrix.py                  ← 매핑 엑셀 생성
│   └── emissions_analysis.py            ← pandas 집계 + matplotlib 그래프
├── sql/
│   └── monitoring_queries.sql           ← 모니터링용 SQL 쿼리 몇 가지
├── prompts/
│   └── ai_regulation_summary_prompt.md  ← 영문 규정 요약 프롬프트 템플릿
├── samples/
│   └── regulation_summary_example.md    ← 위 템플릿 적용 데모
└── results/
    ├── monthly_co2_trend.png
    ├── vessel_efficiency_ranking.png
    ├── route_risk_heatmap.png
    └── analysis_summary.xlsx
```

## 직무소개서와의 매핑

직무소개서에 적혀 있는 요구 역량과 이 저장소의 파일을 대응시킨 표입니다. 제가 면접 준비하면서 정리한 거라 깔끔해 보이는데, 실제 업무는 이 표보다 훨씬 들쭉날쭉하게 굴러갈 거라고 생각해요.

| 직무소개서의 요구 역량 | 이 저장소에서 대응되는 것 |
| --- | --- |
| IMO/EU 해운 환경규제 개념·용어 이해 | `regulation_to_data_matrix.xlsx` — EEXI·CII·EU ETS·FuelEU 등 여덟 건 정리 |
| 온실가스·탄소중립·ESG 이해 | 위 매트릭스의 ESG 공시·Scope 1/3·Poseidon Principles 행 |
| EEXI/CII 및 연료유 종류 기초 | VLSFO/MGO/LNG 3종 연료를 합성 데이터에 반영, 연료별 CF factor 시각화 |
| 해운 운항/항해 용어 | PCTC·DWT·voyage·bunker 등 실제 용어를 스키마·문서에 일관되게 사용 |
| 대체 연료 특성 | 선령·연료별 효율 차이를 시각화해 관찰 |
| 영문 규정·리포트 독해·요약 | `prompts/ai_regulation_summary_prompt.md` + `samples/` 데모 |
| 데이터·통계 해석 | `emissions_analysis.py` + `results/analysis_summary.xlsx` |
| 자료 조사·정리·요약 | 매트릭스 + 규정 요약 템플릿을 묶어 end-to-end 흐름으로 구성 |
| pandas 함수·피벗·필터·시각화 | groupby, pivot_table, stacked bar, horizontal bar, heatmap |
| 생성형 AI 활용 + 의사결정 지원 | 프롬프트 템플릿 + Human-in-the-loop 체크리스트 + `human_review_point` 컬럼 |

직무소개서의 모든 줄을 기계적으로 다 매핑하지는 않았습니다. 연결이 뻔한 항목 몇 개는 중복이라 덜어냈어요.

## 돌려보시려면

Python 3.10 이상이면 됩니다.

```bash
python -m venv .venv
source .venv/bin/activate           # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python src/generate_data.py         # 합성 데이터 CSV 생성
python src/build_matrix.py          # 매핑 엑셀 생성
python src/emissions_analysis.py    # PNG 3장 + 요약 엑셀 생성
```

SQL 쪽은 `sql/monitoring_queries.sql` 에 월별 배출량, 선박 효율 랭킹, High Risk 항차 추출, EU ETS 단계 시나리오, 데이터 품질 검증, 월간 효율 변화(LAG), 항로×연료 히트맵을 CTE·CASE·윈도우 함수로 풀어봤습니다. 특정 DB 엔진에 붙여 실행 검증한 결과는 아니라서, 엔진별 문법 차이가 있을 수 있다는 점은 염두에 두셨으면 해요.

## 합성 데이터 안에서 보이는 패턴

숫자 자체는 제가 만든 가정의 결과니까 현대글로비스 실제 선대와 무관합니다. 그래도 이 가상 데이터 안에서는 몇 가지가 눈에 띕니다.

LNG 연료에 2022~2024년 건조 신조선 3척은 거의 모든 항차에서 Normal 플래그가 붙었습니다. 반대로 VLSFO 를 쓰는 2011~2015년 건조 노후선은 항로에 따라 High Risk 비율이 확연히 높아졌어요. 167 항차 중 74 건이 EU 기항이라, EU ETS 단계적 확대가 진행되면 이 선대 전체의 EUA 부담이 곧바로 실무 이슈가 될 구조라는 것도 보였고요.

이 패턴들은 `analysis_summary.xlsx` 의 by_vessel / by_route / by_fuel 시트에서 정량으로 확인할 수 있게 해뒀습니다.

## 남아 있는 한계

면접에서 먼저 말씀드릴 내용들이라 미리 적습니다.

IMO CII·EEXI 공식은 그대로 구현하지 않았습니다. 보정계수까지 넣는 건 별도 프로젝트가 됩니다. EU ETS 비용 시뮬레이터도 아직 없어요. SQL 쿼리 하나에 간단한 시나리오 집계만 넣어두었고, 연료가격·EUA 가격·환율을 결합한 본격적 추정은 다음 단계로 남겨뒀습니다. FuelEU Maritime 의 WtW(well-to-wake) GHG intensity 는 아직 스키마에 반영하지 못했고, 현재는 Scope 1(TtW) 관점만 다룹니다. 프롬프트 템플릿의 사람 검토 단계는 문서·체크리스트 수준이고, 실제 워크플로우 도구(담당자 승인 기록, 변경이력 추적)로 확장되어야 합니다. SQL 은 엔진에 붙여서 실행 검증은 안 했습니다.

굳이 README 에 이 한계를 적어두는 이유는, 환경규제·컴플라이언스 업무에서 "모른다 / 아직 안 했다" 를 숨기지 않고 기록하는 태도가 장기적으로 더 신뢰를 만든다고 생각해서입니다.

---

_작성: 이정은 · 2026.04_
