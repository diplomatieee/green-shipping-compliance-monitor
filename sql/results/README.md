# SQL 실행 결과 (Snapshot)

`sql/monitoring_queries.sql` 의 7개 쿼리를 SQLite 3.40 에서 실제로 실행한 결과
스냅샷입니다. 실행 스크립트: `sql/run_queries.py`.

| 파일 | 대응 쿼리 | 요약 |
|---|---|---|
| `q1_monthly_co2.csv` | Q1. 월별 CO2 배출량 | 2025년 월별 항차수 / 총 CO2 / 총 연료 |
| `q2_efficiency_ranking_top5.csv` | Q2. 효율 대리지표 상위 5척 | 선박별 평균 effn. index 기반 risk_rank 1~5 |
| `q3_high_risk_voyages.csv` | Q3. High Risk 항차 + 우선순위 라벨 | CASE 로 Priority-1~3 태깅 |
| `q4_eu_ets_scenario.csv` | Q4. EU ETS 단계적 적용 시나리오 | 2025년 적용비율 70% → 예상 EUA 수요(MT) |
| `q5_data_quality.csv` | Q5. 데이터 품질 검증 | 본 합성 데이터에서는 이상치 0건 (header only) |
| `q6_monthly_efficiency_lag.csv` | Q6. 선박별 월간 효율 추세 (LAG) | 전월 대비 증감 |
| `q7_route_fuel_risk.csv` | Q7. 항로×연료 High Risk 비율 | 히트맵의 원천 데이터 |

## 재실행

```bash
python sql/run_queries.py
```

`data/sample_vessel_emissions.csv` 를 SQLite 임시 DB(`sql/_build/vessel_voyages.db`)로
적재한 뒤 쿼리를 실행하고, 결과 CSV 를 본 폴더에 덮어씁니다.

## 주의

- 원본 `monitoring_queries.sql` 은 ANSI SQL 기반이며, `run_queries.py` 에는
  SQLite 문법으로 조정한 동등 쿼리(예: `EXTRACT` → `strftime`)를 담았습니다.
- 실제 운영 DB(Oracle, PostgreSQL 등) 배포 시 쿼리를 해당 엔진 문법에 맞게
  재조정해야 합니다.
- Q5 결과가 비어있는 것은 합성 데이터 생성 시 `co2 = fuel × cf` 관계식을 정확히
  지켰기 때문입니다. 운영 데이터에서는 불일치가 자주 발생하므로, 본 쿼리는
  '검증 로직 템플릿' 목적으로 유지합니다.
