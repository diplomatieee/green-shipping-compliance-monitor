-- ============================================================================
-- monitoring_queries.sql
-- ----------------------------------------------------------------------------
-- 해운 환경규제 모니터링을 위한 SQL 쿼리 예시 모음.
--
-- 본 파일의 목적:
--   sample_vessel_emissions.csv 의 데이터 스키마를 관계형 DB 테이블로 옮겼다고
--   가정했을 때, 컴플라이언스·경영 보고에 필요할 것으로 예상되는 집계 로직을
--   SQL 패턴으로 정리합니다.
--
-- 주의:
--   · 본 쿼리들은 표준 SQL(ANSI) 문법을 기반으로 작성되었으며, 실제 엔진
--     (PostgreSQL, MySQL, Oracle 등)에 따라 함수·문법이 일부 다릅니다.
--   · 본 파일은 학습용이며, 실제 프로덕션 DB 에 연결해 실행하는 용도로 테스트된
--     것은 아닙니다. 컬럼명·테이블명은 본 프로젝트의 CSV 스키마를 참조합니다.
--   · 연료별 CF factor, CII 등급 경계값 등은 실제 IMO MEPC 결의문의 정식
--     파라미터가 아니라, 본 저장소가 학습용 대리지표로 정의한 값입니다.
--
-- 가정한 테이블 구조:
--   vessel_voyages (
--     voyage_id             VARCHAR PRIMARY KEY,
--     vessel_id             VARCHAR,
--     vessel_name           VARCHAR,
--     vessel_type           VARCHAR,
--     built_year            INT,
--     dwt                   INT,
--     voyage_date           DATE,
--     route                 VARCHAR,
--     distance_nm           INT,
--     fuel_type             VARCHAR,
--     fuel_consumption_mt   DECIMAL(12,3),
--     co2_emission_mt       DECIMAL(12,3),
--     cf_factor_used        DECIMAL(6,4),
--     efficiency_index      DECIMAL(10,4),   -- 학습용 대리지표
--     eu_port_call          BOOLEAN,
--     regulation_flag       VARCHAR          -- Normal / Attention / High Risk
--   );
-- ============================================================================


-- ----------------------------------------------------------------------------
-- Q1. 월별 총 CO2 배출량 추이 (Scope 1 관점)
-- ----------------------------------------------------------------------------
-- 용도: 지속가능경영보고서·경영 대시보드·내부 감축 로드맵 대비 실적 추적.
-- 포인트: GROUP BY 와 날짜 함수로 월단위 집계, ROUND 로 소수점 통일.
-- ----------------------------------------------------------------------------
SELECT
    EXTRACT(YEAR  FROM voyage_date)  AS year,
    EXTRACT(MONTH FROM voyage_date)  AS month,
    COUNT(*)                         AS voyage_count,
    ROUND(SUM(co2_emission_mt), 1)   AS total_co2_mt,
    ROUND(SUM(fuel_consumption_mt), 1) AS total_fuel_mt
FROM vessel_voyages
GROUP BY
    EXTRACT(YEAR  FROM voyage_date),
    EXTRACT(MONTH FROM voyage_date)
ORDER BY
    year, month;


-- ----------------------------------------------------------------------------
-- Q2. 선박별 효율 랭킹 TOP 5 (학습용 대리지표 기준)
-- ----------------------------------------------------------------------------
-- 용도: 개선 대상 선박 우선순위 선정, 시정조치 대상 후보 리스트.
-- 포인트: 윈도우 함수 RANK() 로 선박별 평균 효율 대리지표 순위 산정.
-- ----------------------------------------------------------------------------
SELECT *
FROM (
    SELECT
        vessel_id,
        vessel_name,
        built_year,
        ROUND(AVG(efficiency_index), 3) AS avg_efficiency_proxy,
        COUNT(*)                        AS voyage_count,
        RANK() OVER (ORDER BY AVG(efficiency_index) DESC) AS risk_rank
    FROM vessel_voyages
    GROUP BY vessel_id, vessel_name, built_year
) ranked
WHERE risk_rank <= 5
ORDER BY risk_rank;


-- ----------------------------------------------------------------------------
-- Q3. High Risk 항차 추출 + 리스크 구간 라벨링
-- ----------------------------------------------------------------------------
-- 용도: 관리부서 주간 회의용, 연료·항로 조합별 고위험 항차 추출.
-- 포인트: CASE WHEN 으로 비즈니스 규칙을 컬럼으로 풀어내기.
-- ----------------------------------------------------------------------------
SELECT
    voyage_id,
    vessel_name,
    voyage_date,
    route,
    fuel_type,
    co2_emission_mt,
    efficiency_index,
    CASE
        WHEN fuel_type = 'LNG' AND built_year >= 2020
            THEN 'Priority-3 (Low concern)'
        WHEN fuel_type = 'VLSFO' AND built_year < 2015
            THEN 'Priority-1 (Review immediately)'
        WHEN regulation_flag = 'High Risk'
            THEN 'Priority-2 (Scheduled review)'
        ELSE 'Priority-3 (Low concern)'
    END AS review_priority
FROM vessel_voyages
WHERE regulation_flag = 'High Risk'
ORDER BY voyage_date DESC, efficiency_index DESC;


-- ----------------------------------------------------------------------------
-- Q4. EU ETS 단계적 적용 시나리오 시뮬레이션 (CTE 활용)
-- ----------------------------------------------------------------------------
-- 용도: EU 기항 항차 기준 적용비율별(2024:40% / 2025:70% / 2026~:100%)
--       EUA 부담량 개략 추정.
-- 주의: EUA 가격·환율·정확한 적용비율 경계는 본 학습용 예시에서만 유효.
-- 포인트: WITH 절(CTE)로 2단계 집계를 가독성 있게 구성.
-- ----------------------------------------------------------------------------
WITH eu_voyages AS (
    SELECT
        EXTRACT(YEAR FROM voyage_date) AS voyage_year,
        co2_emission_mt
    FROM vessel_voyages
    WHERE eu_port_call = TRUE
),
scaled AS (
    SELECT
        voyage_year,
        SUM(co2_emission_mt) AS total_eu_co2_mt,
        CASE
            WHEN voyage_year = 2024 THEN 0.40
            WHEN voyage_year = 2025 THEN 0.70
            WHEN voyage_year >= 2026 THEN 1.00
            ELSE 0.00
        END AS etsmart_scope_ratio
    FROM eu_voyages
    GROUP BY voyage_year
)
SELECT
    voyage_year,
    ROUND(total_eu_co2_mt, 1)                           AS total_eu_co2_mt,
    etsmart_scope_ratio                                 AS ets_coverage_ratio,
    ROUND(total_eu_co2_mt * etsmart_scope_ratio, 1)     AS estimated_eua_demand_mt
FROM scaled
ORDER BY voyage_year;


-- ----------------------------------------------------------------------------
-- Q5. 데이터 품질 검증 (이상치·누락 감지)
-- ----------------------------------------------------------------------------
-- 용도: 보고 전 기본 품질 체크. 연료소비량이 0 이하이거나, CO2 배출량이 연료
--       소비량 대비 비정상적으로 크거나 작은 행을 선별.
-- 포인트: 간단한 검증 규칙을 CASE 로 기술하고, WHERE 로 이상치만 뽑는 구조.
-- ----------------------------------------------------------------------------
SELECT
    voyage_id,
    vessel_name,
    fuel_consumption_mt,
    co2_emission_mt,
    cf_factor_used,
    CASE
        WHEN fuel_consumption_mt <= 0                               THEN 'Zero-or-negative fuel'
        WHEN co2_emission_mt     <= 0                               THEN 'Zero-or-negative CO2'
        WHEN cf_factor_used IS NULL                                 THEN 'Missing CF factor'
        WHEN ABS(co2_emission_mt - fuel_consumption_mt * cf_factor_used)
             / NULLIF(co2_emission_mt, 0) > 0.05                    THEN 'CO2/fuel*CF mismatch > 5%'
        ELSE 'OK'
    END AS data_quality_flag
FROM vessel_voyages
WHERE fuel_consumption_mt <= 0
   OR co2_emission_mt     <= 0
   OR cf_factor_used IS NULL
   OR ABS(co2_emission_mt - fuel_consumption_mt * cf_factor_used)
        / NULLIF(co2_emission_mt, 0) > 0.05;


-- ----------------------------------------------------------------------------
-- Q6. 선박별 월간 효율 추세 + 전월 대비 변화량 (LAG 활용)
-- ----------------------------------------------------------------------------
-- 용도: 어느 선박의 효율 대리지표가 전월 대비 악화/개선되었는지 추적.
-- 포인트: LAG() 윈도우 함수로 전월 값을 같은 행에 붙여 비교.
-- ----------------------------------------------------------------------------
WITH monthly AS (
    SELECT
        vessel_id,
        vessel_name,
        EXTRACT(YEAR  FROM voyage_date) AS y,
        EXTRACT(MONTH FROM voyage_date) AS m,
        AVG(efficiency_index) AS avg_eff
    FROM vessel_voyages
    GROUP BY
        vessel_id, vessel_name,
        EXTRACT(YEAR FROM voyage_date),
        EXTRACT(MONTH FROM voyage_date)
)
SELECT
    vessel_id,
    vessel_name,
    y AS year,
    m AS month,
    ROUND(avg_eff, 3) AS avg_eff,
    ROUND(
        avg_eff - LAG(avg_eff) OVER (PARTITION BY vessel_id ORDER BY y, m),
        3
    ) AS delta_vs_prev_month
FROM monthly
ORDER BY vessel_id, y, m;


-- ----------------------------------------------------------------------------
-- Q7. 항로×연료 조합별 위험 비율 (히트맵 대응 집계)
-- ----------------------------------------------------------------------------
-- 용도: emissions_analysis.py 가 matplotlib 으로 시각화하는 heatmap 의
--       원천 데이터에 해당. 항로·연료 조합의 High Risk 비율을 SQL 로 계산.
-- 포인트: 조건부 집계(COUNT CASE WHEN) 로 비율을 한 번에 산출.
-- ----------------------------------------------------------------------------
SELECT
    route,
    fuel_type,
    COUNT(*) AS total_voyages,
    SUM(CASE WHEN regulation_flag = 'High Risk' THEN 1 ELSE 0 END) AS high_risk_voyages,
    ROUND(
        100.0 *
        SUM(CASE WHEN regulation_flag = 'High Risk' THEN 1 ELSE 0 END)
        / NULLIF(COUNT(*), 0),
        1
    ) AS high_risk_pct
FROM vessel_voyages
GROUP BY route, fuel_type
ORDER BY route, fuel_type;


-- ============================================================================
-- 사용 방법
-- ----------------------------------------------------------------------------
-- 1. 로컬 DB(PostgreSQL/SQLite 등)에 vessel_voyages 테이블을 생성한 뒤
--    sample_vessel_emissions.csv 를 적재합니다.
-- 2. 본 파일의 각 쿼리를 개별 실행하며 결과를 확인합니다.
-- 3. 실제 실행 결과 샘플은 sql/results/ 폴더에서 확인 가능합니다
--    (SQLite 3.40 기준으로 작성자가 실행해 저장한 결과).
-- 4. 본 파일의 CASE·CTE·윈도우함수 패턴은 해상 친환경 직무의
--    환경규제 실적 데이터 집계, 이상치 점검, 월간 모니터링 보고서 작성
--    업무에 적용 가능한 SQL 사고 흐름을 보여주기 위한 예시입니다.
-- ============================================================================
