"""
generate_data.py
----------------
PCTC(자동차운반선) 선대 10척 × 12개월 × 1~2항차/월 의 합성 운항 데이터를
생성합니다. 출력 파일: data/sample_vessel_emissions.csv

왜 합성 데이터인가
------------------
실제 선사 데이터는 영업·보안상 이유로 외부 공개가 어렵고, 본 저장소의
목적도 특정 선사 실적을 평가하는 것이 아니라 '규제 의무사항을 데이터
필드로 옮기는 사고 흐름'을 시연하는 데 있습니다. 따라서 스키마는
실무 감각을 반영하되 값은 전부 재현 가능한 합성값을 사용합니다.

설계 요지
---------
- 선종: PCTC(Pure Car and Truck Carrier). DWT 약 20,000~28,000 범위.
- 연료별 CO2 환산 계수(CF factor): IMO MEPC 결의문 등 공개된 대표값을
  고정값으로 적용. VLSFO 3.114, MGO 3.206, LNG 2.750 (tCO2/t fuel).
  실제 운영에서는 연료 배치별로 소폭 차이가 발생합니다.
- 항로: 동아시아 - 북미/유럽/중동 주요 자동차 수출 항로를 가정.
  eu_port_call 플래그는 EU ETS(Directive 2023/959) 적용 판정에 사용.
- efficiency_index: CO2 /(DWT × distance) × 1e6. IMO CII 의 기본 구조에서
  보정계수·연도별 감축률을 제거한 학습용 단순 대리지표이며, 공식 CII
  산식·등급 경계값과 다릅니다(주의: v2 로드맵에서 MEPC.354(78) 기반
  정식 구현 예정).
- regulation_flag: 본 저장소 내부 임계값 규칙에 따른 관리 플래그.
  IMO 공식 A~E 등급이 아닙니다.

재현성
------
`random.seed(42)` 로 고정하여 동일 환경에서 동일 CSV 가 재생성됩니다.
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

# --- IMO CF factor (fuel consumption → CO2 emission) ---
# 출처: IMO MEPC 결의문 공개 대표값을 학습 목적으로 인용.
# 실제 MRV/ETS 보고에서는 MEPC.364(79) 등 적용 시점의 공식 최신 결의문과
# 연료 배치별 배출계수 검증값을 기준으로 확인해야 합니다.
CF_FACTOR = {
    "VLSFO": 3.114,   # tCO2 per t fuel
    "MGO":   3.206,
    "LNG":   2.750,   # Well-to-Wake 관점이 아닌 Tank-to-Wake 값. FuelEU Maritime 에서는 WtW 재계산 필요.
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

                # efficiency_index = CO2 /(DWT × distance) × 1e6
                # - IMO CII(MEPC.354(78))가 분자로 CO2, 분모로 용선량·거리 지표를 두는
                #   구조에서 '비율' 아이디어만 가져온 학습용 대리지표입니다.
                # - 공식 CII는 보정계수(cp, Z factor)·연도별 감축률·선종별 경계값 등이
                #   적용되며, 본 산식과 결과값·등급은 일치하지 않습니다.
                efficiency_index = round(
                    (co2_emission_mt * 1_000_000) / (vessel["dwt"] * route["distance_nm"]), 3
                )

                # 관리 플래그 — 본 저장소 내부 임계값 규칙.
                # IMO 공식 A~E 등급 경계가 아니며, 분포를
                # Normal 50% / Attention 30% / High Risk 20% 대역으로 보이도록 조정.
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
