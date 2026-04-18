# References — 규제 원문 공식 출처

본 저장소의 `regulation_to_data_matrix.xlsx`, `prompts/`, `src/` 가 참고한 국제·EU·국내 규제의 공식 출처를 정리한 문서입니다. 본 저장소의 해석이 원문보다 우선할 수는 없으며, 실무 적용 시에는 반드시 아래 원문·공식 가이드라인·최신 개정본을 대조해야 합니다.

> 본 저장소의 요약·대리지표는 학습용이며, 공식 해석을 대체하지 않습니다.

---

## 1. IMO (International Maritime Organization)

| 항목 | 공식 출처 |
|---|---|
| MARPOL Annex VI (대기오염 방지) | <https://www.imo.org/en/OurWork/Environment/Pages/Air-Pollution.aspx> |
| EEXI (Energy Efficiency Existing Ship Index) — MEPC.333(76) 등 | <https://www.imo.org/en/MediaCentre/HotTopics/Pages/EEXI-CII-FAQ.aspx> |
| CII (Carbon Intensity Indicator) — MEPC.336(76), MEPC.354(78) 등 | <https://www.imo.org/en/MediaCentre/HotTopics/Pages/EEXI-CII-FAQ.aspx> |
| SEEMP (Ship Energy Efficiency Management Plan) | <https://www.imo.org/en/OurWork/Environment/Pages/SEEMP.aspx> |
| 2023 IMO GHG Strategy (MEPC.377(80)) | <https://www.imo.org/en/MediaCentre/PressBriefings/pages/Revised-GHG-reduction-strategy-for-global-shipping-adopted-.aspx> |
| Sulphur limit 0.5% (MARPOL Annex VI Reg. 14) | <https://www.imo.org/en/MediaCentre/HotTopics/Pages/Sulphur-2020.aspx> |

### 검토 포인트
- CII 등급 경계값·보정계수(cp, Z factor)는 `MEPC.354(78)` 및 후속 결의문에 수록됩니다.
- EEXI·CII 산정 가이드라인은 MEPC 회의 결과마다 개정되므로, 적용 시점의 최신 MEPC 결의문을 기준으로 확인이 필요합니다.
- 본 저장소의 `efficiency_index`는 공식 CII 산식이 아닌 학습용 대리지표입니다.

---

## 2. EU (European Union)

| 항목 | 공식 출처 |
|---|---|
| EU ETS 해운 편입 — Directive (EU) 2023/959 | <https://eur-lex.europa.eu/eli/dir/2023/959/oj> |
| FuelEU Maritime — Regulation (EU) 2023/1805 | <https://eur-lex.europa.eu/eli/reg/2023/1805/oj> |
| EU MRV (Monitoring, Reporting and Verification) — Regulation (EU) 2015/757 | <https://eur-lex.europa.eu/eli/reg/2015/757/oj> |
| European Commission — Reducing emissions from the shipping sector | <https://climate.ec.europa.eu/eu-action/transport/reducing-emissions-shipping-sector_en> |

### 검토 포인트
- EU ETS 해운 편입 적용비율: 2024년 40% → 2025년 70% → 2026년 이후 100%
- 본 저장소의 `Q4` 쿼리는 위 적용비율 경계만 차용했으며, EUA 가격·환율·공식 검증 절차는 반영하지 않았습니다.
- FuelEU Maritime은 Well-to-Wake(WtW) GHG intensity 기준을 적용하므로, 본 저장소의 Tank-to-Wake 중심 스키마는 v2에서 확장이 필요합니다.

---

## 3. 국내 (Republic of Korea)

| 항목 | 공식 출처 |
|---|---|
| 해양수산부 — 해운 분야 탄소중립 정책 | <https://www.mof.go.kr> |
| 금융위원회 — ESG 공시 로드맵 | <https://www.fsc.go.kr> |
| K-ESG 가이드라인 (산업통상자원부) | <https://www.motie.go.kr> |
| 한국선급(KR) — 친환경 선박 인증·컨설팅 | <https://www.krs.co.kr> |

### 검토 포인트
- ESG 공시 의무화 시점·적용대상·공시 항목은 현재 진행 중인 논의이므로, 적용 시점의 금융위·거래소 공지를 기준으로 확인이 필요합니다.

---

## 4. 금융·자본조달 관련

| 항목 | 공식 출처 |
|---|---|
| Poseidon Principles — 해운 금융 기후정렬 프레임워크 | <https://www.poseidonprinciples.org> |
| Sea Cargo Charter — 화주 기후정렬 프레임워크 | <https://www.seacargocharter.org> |
| TCFD (Task Force on Climate-related Financial Disclosures) | <https://www.fsb-tcfd.org> |

---

## 5. 참고·분석 자료 (학습 시 참고한 2차 자료)

실제 규제 해석은 공식 원문을 우선합니다. 아래는 배경 학습용으로 참고한 일반 자료입니다.

- DNV — Maritime Forecast to 2050 (에너지 전환 시나리오)
- Lloyd's Register — Fuel for Thought 시리즈
- Clarksons Research — 해운 시장 통계
- 한국해양수산개발원(KMI) — 해운 환경규제 동향 보고서

---

## 6. 주의

- 본 문서의 링크는 작성 시점(2026.04) 기준이며, 이후 이관·개정될 수 있습니다.
- 본 저장소의 요약·매트릭스·SQL 쿼리는 학습 목적이며, 공식 해석·인증·컨설팅 업무를 대체하지 않습니다.
- 실무에서 본 자료를 참고할 경우, 반드시 공식 원문·최신 개정본·사내 컴플라이언스 담당자 검토를 병행해야 합니다.

---

_최종 정리: 이정은 · 2026.04_
