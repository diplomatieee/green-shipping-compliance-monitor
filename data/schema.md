# Data Schema — sample_vessel_emissions.csv

본 문서는 `sample_vessel_emissions.csv`의 컬럼 스펙과 값 범위, 주의사항을 정리합니다. 본 데이터는 실제 현대글로비스 선대가 아닌 합성 데이터(synthetic data)이며, 스키마·분포는 학습·시연용으로 설계되었습니다.

---

## 1. 데이터 개요

| 항목 | 값 |
|---|---|
| 선종 | PCTC (Pure Car and Truck Carrier) |
| 선박 수 | 10척 |
| 기간 | 2025년 1월 ~ 12월 (12개월) |
| 항차 수 | 167 |
| EU 기항 항차 수 | 74 |
| 파일 형식 | UTF-8, CSV, 1행 header |

---

## 2. 컬럼 스펙

| 컬럼명 | 타입 | 필수 | 설명 |
|---|---|---|---|
| `vessel_id` | string | O | 선박 고유 ID (예: `GLV-PCTC-001`) |
| `vessel_name` | string | O | 가상 선박명 (예: `GREEN PIONEER`) |
| `vessel_type` | string | O | 선종. 본 데이터에서는 모두 `PCTC` |
| `built_year` | int | O | 건조년도 (2011–2024 범위) |
| `dwt` | int | O | 재화중량톤수 (Deadweight Tonnage) |
| `voyage_id` | string | O | 항차 고유 ID (`{vessel_id}-{YYYY}-{MM}-{seq}`) |
| `voyage_date` | date (ISO 8601) | O | 항차 출항일 (예: `2025-01-09`) |
| `route` | string | O | 항로 표기 (예: `Ulsan - Zeebrugge`) |
| `distance_nm` | int | O | 항차 거리 (nautical miles) |
| `fuel_type` | enum | O | `VLSFO` / `MGO` / `LNG` |
| `fuel_consumption_mt` | decimal(12,3) | O | 항차 연료 소비량 (metric tons) |
| `co2_emission_mt` | decimal(12,3) | O | CO₂ 배출량 (metric tons). `fuel_consumption_mt × cf_factor_used` |
| `cf_factor_used` | decimal(6,4) | O | 연료별 CO₂ 환산 계수. 본 저장소에서는 IMO 공개 대표값 사용 |
| `efficiency_index` | decimal(10,4) | O | **학습용 대리지표**. 공식 CII 산식이 아님 |
| `eu_port_call` | boolean | O | EU 기항 여부 (`True` / `False`) |
| `regulation_flag` | enum | O | `Normal` / `Attention` / `High Risk` |

---

## 3. 값 도메인·분포

### 3.1 연료별 CO₂ 환산 계수 (`cf_factor_used`)

| 연료 | CF factor (tCO₂/t fuel) |
|---|---|
| VLSFO | 3.114 |
| MGO | 3.206 |
| LNG | 2.750 |

위 값은 IMO MARPOL Annex VI·MEPC 결의문에서 공개된 대표값 범위를 참고해 합성 데이터에 고정값으로 적용한 것입니다. 실제 운영에서는 연료 배치(batch)·공급처별로 소폭 차이가 발생합니다.

### 3.2 `regulation_flag` 생성 규칙 (합성 데이터용)

본 컬럼은 실제 IMO CII 등급이 아니며, 본 저장소가 학습용으로 정의한 간이 규칙입니다.

- `High Risk` — `efficiency_index` 상위 25%
- `Attention` — `efficiency_index` 상위 25–75%
- `Normal` — `efficiency_index` 하위 25% (효율이 좋을수록 낮은 값)

### 3.3 선령·연료 조합

| 건조년도 구간 | 주 연료 |
|---|---|
| 2022–2024 | LNG (3척) |
| 2016–2021 | MGO, VLSFO 혼합 |
| 2011–2015 | VLSFO 중심 |

---

## 4. 본 데이터의 한계

- **합성 데이터**: 실제 선사 운영 데이터가 아닙니다. 스키마·분포는 실무 감각을 반영했으나, 특정 선사·항로·시기를 대표하지 않습니다.
- **대리지표**: `efficiency_index`·`regulation_flag`는 공식 IMO CII 산식·등급 경계값이 아닌 학습용 단순 대리지표입니다.
- **CF factor**: 연료별로 고정값을 적용했으며, 실제 운영에서 발생하는 배치별 편차를 반영하지 않았습니다.
- **일자 해상도**: 항차 출항일 기준 날짜만 기록했으며, 실제 MRV 보고에 필요한 입·출항 타임스탬프·연료 탱크 소비량·발전량 등 세부 데이터는 포함하지 않았습니다.

---

## 5. 운영 데이터로 확장할 때 추가가 필요한 컬럼 (v2)

실무 모니터링 시스템에 올릴 경우, 본 스키마에 아래 컬럼을 추가하는 것이 일반적입니다.

- `imo_number` — IMO 고유식별번호
- `departure_timestamp`, `arrival_timestamp` — 입·출항 시각 (UTC)
- `main_engine_power_kw`, `aux_engine_power_kw`
- `cargo_weight_mt` — 화물 실적 (CII 분모 산정에 필요)
- `port_stay_hours`, `at_berth_consumption_mt` — 접안 연료 소비
- `mrv_verifier` — MRV 제3자 검증자 정보
- `euets_ua_required_t`, `fueleu_compliance_balance_gco2e_mj` — 규제별 실적값

---

_최종 정리: 이정은 · 2026.04_
