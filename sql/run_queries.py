"""
run_queries.py
--------------
`sql/monitoring_queries.sql` 에 정의된 7개 쿼리를 SQLite 에서 실제로 실행하고,
결과를 `sql/results/` 디렉토리에 CSV 로 저장하는 스크립트입니다.

실행
----
    python sql/run_queries.py

동작
----
1) 임시 SQLite DB(`sql/_build/vessel_voyages.db`) 생성
2) `data/sample_vessel_emissions.csv` 를 `vessel_voyages` 테이블로 적재
3) SQLite 문법으로 번역된 7개 쿼리 실행
4) 각 쿼리 결과를 `sql/results/qN_<name>.csv` 로 저장

주의
----
- 원본 `monitoring_queries.sql` 은 ANSI SQL 기반으로 작성되어 있어,
  SQLite 에서 실행하려면 일부 문법 조정(EXTRACT → strftime 등)이 필요합니다.
  아래 QUERIES 딕셔너리에는 SQLite 용으로 조정한 동등 버전을 담았습니다.
- 실행 결과는 보고서·시연 용 스냅샷이며, 실 운영 DB(Oracle, PostgreSQL 등)
  배포 시 쿼리를 해당 엔진 문법에 맞게 재조정해야 합니다.
"""

from __future__ import annotations

import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_CSV = ROOT / "data" / "sample_vessel_emissions.csv"
DB_DIR = ROOT / "sql" / "_build"
DB_PATH = DB_DIR / "vessel_voyages.db"
RESULTS_DIR = ROOT / "sql" / "results"

SCHEMA = """
CREATE TABLE IF NOT EXISTS vessel_voyages (
    vessel_id            TEXT,
    vessel_name          TEXT,
    vessel_type          TEXT,
    built_year           INTEGER,
    dwt                  INTEGER,
    voyage_id            TEXT PRIMARY KEY,
    voyage_date          TEXT,
    route                TEXT,
    distance_nm          INTEGER,
    fuel_type            TEXT,
    fuel_consumption_mt  REAL,
    co2_emission_mt      REAL,
    cf_factor_used       REAL,
    efficiency_index     REAL,
    eu_port_call         INTEGER,
    regulation_flag      TEXT
);
"""

# --- SQLite-compatible translations of monitoring_queries.sql ---
QUERIES: dict[str, str] = {
    "q1_monthly_co2": """
        SELECT
            CAST(strftime('%Y', voyage_date) AS INTEGER) AS year,
            CAST(strftime('%m', voyage_date) AS INTEGER) AS month,
            COUNT(*)                                     AS voyage_count,
            ROUND(SUM(co2_emission_mt), 1)               AS total_co2_mt,
            ROUND(SUM(fuel_consumption_mt), 1)           AS total_fuel_mt
        FROM vessel_voyages
        GROUP BY strftime('%Y', voyage_date), strftime('%m', voyage_date)
        ORDER BY year, month;
    """,
    "q2_efficiency_ranking_top5": """
        SELECT *
        FROM (
            SELECT
                vessel_id,
                vessel_name,
                built_year,
                ROUND(AVG(efficiency_index), 3)                    AS avg_efficiency_proxy,
                COUNT(*)                                           AS voyage_count,
                RANK() OVER (ORDER BY AVG(efficiency_index) DESC)  AS risk_rank
            FROM vessel_voyages
            GROUP BY vessel_id, vessel_name, built_year
        )
        WHERE risk_rank <= 5
        ORDER BY risk_rank;
    """,
    "q3_high_risk_voyages": """
        SELECT
            voyage_id,
            vessel_name,
            voyage_date,
            route,
            fuel_type,
            co2_emission_mt,
            efficiency_index,
            CASE
                WHEN fuel_type = 'LNG'   AND built_year >= 2020 THEN 'Priority-3 (Low concern)'
                WHEN fuel_type = 'VLSFO' AND built_year <  2015 THEN 'Priority-1 (Review immediately)'
                WHEN regulation_flag = 'High Risk'              THEN 'Priority-2 (Scheduled review)'
                ELSE 'Priority-3 (Low concern)'
            END AS review_priority
        FROM vessel_voyages
        WHERE regulation_flag = 'High Risk'
        ORDER BY voyage_date DESC, efficiency_index DESC;
    """,
    "q4_eu_ets_scenario": """
        WITH eu_voyages AS (
            SELECT
                CAST(strftime('%Y', voyage_date) AS INTEGER) AS voyage_year,
                co2_emission_mt
            FROM vessel_voyages
            WHERE eu_port_call = 1
        ),
        scaled AS (
            SELECT
                voyage_year,
                SUM(co2_emission_mt) AS total_eu_co2_mt,
                CASE
                    WHEN voyage_year  = 2024 THEN 0.40
                    WHEN voyage_year  = 2025 THEN 0.70
                    WHEN voyage_year >= 2026 THEN 1.00
                    ELSE 0.00
                END AS ets_coverage_ratio
            FROM eu_voyages
            GROUP BY voyage_year
        )
        SELECT
            voyage_year,
            ROUND(total_eu_co2_mt, 1)                        AS total_eu_co2_mt,
            ets_coverage_ratio,
            ROUND(total_eu_co2_mt * ets_coverage_ratio, 1)   AS estimated_eua_demand_mt
        FROM scaled
        ORDER BY voyage_year;
    """,
    "q5_data_quality": """
        SELECT
            voyage_id,
            vessel_name,
            fuel_consumption_mt,
            co2_emission_mt,
            cf_factor_used,
            CASE
                WHEN fuel_consumption_mt <= 0 THEN 'Zero-or-negative fuel'
                WHEN co2_emission_mt     <= 0 THEN 'Zero-or-negative CO2'
                WHEN cf_factor_used IS NULL   THEN 'Missing CF factor'
                WHEN ABS(co2_emission_mt - fuel_consumption_mt * cf_factor_used)
                     / NULLIF(co2_emission_mt, 0) > 0.05
                    THEN 'CO2/fuel*CF mismatch > 5%'
                ELSE 'OK'
            END AS data_quality_flag
        FROM vessel_voyages
        WHERE fuel_consumption_mt <= 0
           OR co2_emission_mt     <= 0
           OR cf_factor_used IS NULL
           OR ABS(co2_emission_mt - fuel_consumption_mt * cf_factor_used)
                / NULLIF(co2_emission_mt, 0) > 0.05;
    """,
    "q6_monthly_efficiency_lag": """
        WITH monthly AS (
            SELECT
                vessel_id,
                vessel_name,
                CAST(strftime('%Y', voyage_date) AS INTEGER) AS y,
                CAST(strftime('%m', voyage_date) AS INTEGER) AS m,
                AVG(efficiency_index) AS avg_eff
            FROM vessel_voyages
            GROUP BY vessel_id, vessel_name,
                     strftime('%Y', voyage_date),
                     strftime('%m', voyage_date)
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
    """,
    "q7_route_fuel_risk": """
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
    """,
}


def _to_bool_int(v: str) -> int:
    return 1 if str(v).strip().lower() in ("true", "1", "t", "yes") else 0


def build_db() -> None:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(SCHEMA)
        with DATA_CSV.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = [
                (
                    r["vessel_id"],
                    r["vessel_name"],
                    r["vessel_type"],
                    int(r["built_year"]),
                    int(r["dwt"]),
                    r["voyage_id"],
                    r["voyage_date"],
                    r["route"],
                    int(r["distance_nm"]),
                    r["fuel_type"],
                    float(r["fuel_consumption_mt"]),
                    float(r["co2_emission_mt"]),
                    float(r["cf_factor_used"]),
                    float(r["efficiency_index"]),
                    _to_bool_int(r["eu_port_call"]),
                    r["regulation_flag"],
                )
                for r in reader
            ]
        conn.executemany(
            "INSERT INTO vessel_voyages VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            rows,
        )
        conn.commit()


def run_and_save() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        for name, sql in QUERIES.items():
            cur = conn.execute(sql)
            cols = [c[0] for c in cur.description]
            out = RESULTS_DIR / f"{name}.csv"
            with out.open("w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(cols)
                writer.writerows(cur.fetchall())
            print(f"  - {out.relative_to(ROOT)}")


def main() -> None:
    if not DATA_CSV.exists():
        raise SystemExit(
            f"[run_queries] 입력 CSV 를 찾을 수 없습니다: {DATA_CSV}\n"
            "  먼저 `python src/generate_data.py` 를 실행하세요."
        )
    build_db()
    print("=== SQLite 실행 결과 (sql/results/) ===")
    run_and_save()


if __name__ == "__main__":
    main()
