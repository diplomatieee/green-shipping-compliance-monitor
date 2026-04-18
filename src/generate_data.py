"""
generate_data.py
----------------
가상 선박 운항 데이터를 생성합니다.
※ 모든 데이터는 학습용 합성 데이터(synthetic data)이며,
  실제 현대글로비스 또는 어떤 선사의 운항 데이터와도 무관합니다.

설계 참고:
- PCTC(Pure Car & Truck Carrier) 중심, DWT 약 20,000~30,000 범위
- IMO CF factor (fuel to CO2 conversion) 실제 값 참고:
    VLSFO: 3.114, MGO: 3.206, LNG: 2.750
    (MEPC.364(79) Annex 1)
- 항로는 동아시아-북미/유럽/중동 주요 자동차 수출 항로 가정
"""

import csv
import random
from datetime import date
from pathlib import Path

random.seed(42)  # 재현성 확보

OUT_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_vessel_emissions.csv"

# --- 선박 마스터 (가상) ---
VESSELS = [
    {"vessel_id": "GLV-PCTC-001", "vessel_name": "GREEN PIONEER",     "dwt": 22800, "main_fuel": "VLSFO", "built_year": 2015},
    {"vessel_id": "GLV-PCTC-002", "vessel_name": "GREEN VOYAGER",     "dwt": 21500, "main_fuel": "VLSFO", "built_year": 2013},
    {"vessel_id": "GLV-PCTC-003", "vessel_name": "GREEN HORIZON",     "dwt": 24600, "main_fuel": "VLSFO", "built_year": 2017},
    {"vessel_id": "GLV-PCTC-004", "vessel_name": "GREEN ATLAS",       "dwt": 19800, "main_fuel": "MGO",   "built_year": 2011},
    {"vessel_id": "GLV-PCTC-005", "vessel_name": "GREEN AURORA",      "dwt": 25300, "main_fuel": "LNG",   "built_year": 2022},
    {"vessel_id": "GLV-PCTC-006", "vessel_name": "GREEN NAVIGATOR",   "dwt": 23100, "main_fuel": "VLSFO", "built_year": 2016},
    {"vessel_id": "GLV-PCTC-007", "vessel_name": "GREEN ODYSSEY",     "dwt": 26800, "main_fuel": "LNG",   "built_year": 2023},
    {"vessel_id": "GLV-PCTC-008", "vessel_name": "GREEN CASCADE",     "dwt": 20400, "main_fuel": "VLSFO", "built_year": 2012},
    {"vessel_id": "GLV-PCTC-009", "vessel_name": "GREEN MERIDIAN",    "dwt": 22000, "main_fuel": "VLSFO", "built_year": 2014},
    {"vessel_id": "GLV-PCTC-010", "vessel_name": "GREEN SOLSTICE",    "dwt": 27500, "main_fuel": "LNG",   "built_year": 2024},
]

# --- 항로 마스터 (가상, 실거리 근사) ---
# eu_port_call 플래그는 EU ETS 적용 여부 판단에 사용
ROUTES = [
    {"route": "Pyeongtaek - Los Angeles",  "distance_nm": 5200, "eu_port_call": False},
    {"route": "Ulsan - Zeebrugge",         "distance_nm": 11000, "eu_port_call": True},
    {"route": "Pyeongtaek - Bremerhaven",  "distance_nm": 11200, "eu_port_call": True},
    {"route": "Ulsan - Jeddah",            "distance_nm": 7400, "eu_port_call": False},
    {"route": "Pyeongtaek - Singapore",    "distance_nm": 2700, "eu_port_call": False},
    {"route": "Ulsan - Southampton",       "distance_nm": 11500, "eu_port_call": True},
    {"route": "Pyeongtaek - Port Hueneme", "distance_nm": 5400, "eu_port_call": False},
    {"route": "Ulsan - Rotterdam",         "distance_nm": 11100, "eu_port_call": True},
]

# --- IMO CF factor (fuel consumption -> CO2 emission) ---
# 출처: IMO MEPC.364(79) Annex 1 (실제 공개 수치, 학습 목적 인용)
CF_FACTOR = {
    "VLSFO": 3.114,
    "MGO":   3.206,
    "LNG":   2.750,
}

# 연료별 단위거리당 소비량 기준 (MT/1000nm) - 선형 근사치 (학습용 가정값)
# PCTC 평균 소모율을 참고해 기준 밴드를 설정하고, 선박/월별 변동을 줌
BASE_CONSUMPTION_PER_1000NM = {
    "VLSFO": 38.0,   # 약 30~40 MT/1000nm (실제 PCTC 범위)
    "MGO":   36.0,
    "LNG":   32.0,   # LNG는 에너지 밀도 차이로 MT 기준 상대적 낮음
}


def generate():
    rows = []
    for vessel in VESSELS:
        fuel = vessel["main_fuel"]
        # 선령에 따라 효율 열화 가정 (학습용 가정)
        age_penalty = max(0.0, (2026 - vessel["built_year"]) * 0.01)  # 1%/year
        for month in range(1, 13):
            # 월별 1-2 항차 가정
            n_voy = random.choice([1, 1, 2])
            for v_idx in range(n_voy):
                route = random.choice(ROUTES)
                # 소비량: 기본소비율 × 거리 × (1 + 노후도 + 월별변동)
                noise = random.uniform(-0.07, 0.09)
                consumption_rate = BASE_CONSUMPTION_PER_1000NM[fuel] * (1 + age_penalty + noise)
                fuel_consumption_mt = round(consumption_rate * route["distance_nm"] / 1000, 2)
                co2_emission_mt = round(fuel_consumption_mt * CF_FACTOR[fuel], 2)

                # efficiency_index = CO2/(DWT*distance) * 1,000,000
                # (실제 CII 계산 공식의 기본 구조를 참고한 학습용 대리지표.
                #  실제 CII 공식·등급 경계값과는 완전히 동일하지 않습니다.)
                efficiency_index = round(
                    (co2_emission_mt * 1_000_000) / (vessel["dwt"] * route["distance_nm"]), 3
                )

                # 관리 플래그 (학습용 임계값 기반 — 실제 IMO CII 등급 경계 아님)
                # 분포는 약 Normal 50% / Attention 30% / High Risk 20% 를 목표로 설정
                if efficiency_index < 4.5:
                    flag = "Normal"
                elif efficiency_index < 6.0:
                    flag = "Attention"
                else:
                    flag = "High Risk"

                voyage_date = date(2025, month, random.randint(1, 28)).isoformat()
                voyage_id = f"{vessel['vessel_id']}-2025-{month:02d}-{v_idx+1:02d}"

                rows.append({
                    "vessel_id": vessel["vessel_id"],
                    "vessel_name": vessel["vessel_name"],
                    "vessel_type": "PCTC",
                    "built_year": vessel["built_year"],
                    "dwt": vessel["dwt"],
                    "voyage_id": voyage_id,
                    "voyage_date": voyage_date,
                    "route": route["route"],
                    "distance_nm": route["distance_nm"],
                    "fuel_type": fuel,
                    "fuel_consumption_mt": fuel_consumption_mt,
                    "co2_emission_mt": co2_emission_mt,
                    "cf_factor_used": CF_FACTOR[fuel],
                    "efficiency_index": efficiency_index,
                    "eu_port_call": route["eu_port_call"],
                    "regulation_flag": flag,
                })

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"[generate_data] {len(rows)}개 항차 데이터를 생성했습니다: {OUT_PATH}")


if __name__ == "__main__":
    generate()
