# Before / After — AI 초벌 요약 vs 사람 검토본

본 문서는 `prompts/ai_regulation_summary_prompt.md` 의 템플릿이 만든 **AI 초벌
출력**과, 법학·정치외교학 배경의 저자가 원문·공개자료를 대조해 보정한 **사람
검토본** 을 나란히 비교해, 생성형 AI 를 "속도 도구" 로 쓰되 판단은 사람이
한다는 Human-in-the-loop 원칙이 실제 워크플로우에서 어떻게 작동하는지를
보여주기 위한 예시입니다.

> 본 문서는 템플릿 적용 데모이며, 법적 검증이 완료된 요약이 아닙니다. 실제
> 업무에 적용 시에는 원문 대조와 담당자 결재가 필수입니다.

---

## 대상

**EU ETS 해운 편입 — Directive (EU) 2023/959** 중 단계적 적용 비율 조항 영역

---

## 1. AI 초벌 (프롬프트 첫 출력, 가공 전)

```
Regulation: EU ETS Maritime
Effective: 2024
Obligation: Ships need to surrender allowances for their CO2 emissions.
Scope: Vessels calling EU ports.
Key dates: 40% in 2024, 70% in 2025, 100% from 2026.
Risk: Fines if not enough allowances submitted.
```

**관찰되는 문제점 (전형적 실수)**

1. **근거 조문 누락** — Directive 번호는 있지만 조 번호·적용대상 명세 없음.
2. **"Ships" 의 범위가 모호** — 실제 조항은 5,000GT 이상 여객·화물선으로
   제한됨. 이 범위를 누락하면 소형선 전체를 보고 대상으로 착각할 수 있음.
3. **"Fines" 만 언급** — 실제로는 배출권 상환 의무·보고 누락 벌과금·항만
   입항 제한 등 복수 제재가 존재. 단일 리스크로 압축하면 대응 우선순위가
   왜곡됨.
4. **EEA 포함 여부 불명확** — EU ETS 해운 편입은 EU 27개국뿐 아니라 EEA
   (Iceland/Liechtenstein/Norway)까지 적용되지만, 초벌에는 이 정보가 없음.
5. **예외·면제 조항 언급 없음** — 예를 들어 'non-EU port 간 항차 배출량의
   50% 만 적용' 같은 구조를 빠뜨리면 비용 추정이 크게 어긋남.

---

## 2. 사람 검토본 (원문·공개자료 대조 후)

```
Regulation     : EU ETS — Maritime Inclusion (Directive (EU) 2023/959)
                 amending Directive 2003/87/EC
Applies to     : 5,000 GT 이상 여객·화물선. EU 27개국 + EEA 3개국(IS/LI/NO) 기항.
Key dates      : 2024-01-01 시행
                 · 2024: 배출량의 40%
                 · 2025: 배출량의 70%
                 · 2026~: 배출량의 100% 상환
                 · 메탄(CH4)·아산화질소(N2O) 포함 시점: 2026-01-01 (별도)
Scope of trips : EU 항구 간 항차 100% 산정, EU ↔ 비EU 항차 50% 산정.
                 (접안·정박 중 배출도 산정 대상에 포함)
Obligations    : (1) 연간 CO2eq 배출량 MRV 검증자 확인 후 보고
                 (2) Shipping Company 가 EUA 를 매년 4월 30일까지 상환
                 (3) 2025년 이후 미이행 시 운영 제한·공표 등 제재
Exemptions     : 외딴 섬(islands) 일부 항로, 극지방 항로 등 한시 예외 (Art.3gc 계열)
                 → 원문 확인 필수.
Data required  : voyage_id, voyage_date, co2_emission_mt, eu_port_call,
                 company_id, MRV_verifier_signoff, eua_surrendered_t
Risks          : (i)  배출권 조달 실패 → 환매 비용·제재금
                 (ii) 보고 오류·누락 → MRV 재검증·공표 리스크
                 (iii) Shipping company 변경 시 책임승계 불일치
Human review   : (a) "shipping company" 주체 정의 — 운항자 vs 선주 구분
                 (b) EEA 기항 처리 로직 — 시스템 내 국가 마스터 검증
                 (c) 예외 조항의 적용여부 — 법무 검토 후 적용
                 (d) EUA 조달·상환 업무는 재무부서·법무부서 승인 서명 필수
Source         : Directive (EU) 2023/959 — EUR-Lex
                 https://eur-lex.europa.eu/eli/dir/2023/959/oj
Last reviewed  : 2026-04-18 by applicant (draft demo)
```

---

## 3. 무엇이 달라졌는가

| 축 | AI 초벌 | 사람 검토본 |
|---|---|---|
| 근거 조문 | Directive 번호만 | Directive 번호 + 개정 대상(2003/87/EC) + 관련 조문 영역 |
| 적용대상 | "Ships" | 5,000GT 이상 여객·화물선 + EEA 포함 범위 |
| 항차 범위 | 명시 없음 | EU-EU 100%, EU-비EU 50% 구조 명시 |
| 의무 흐름 | "상환" 한 줄 | MRV 검증 → EUA 상환(4/30) → 미이행시 공표 |
| 제재 | "벌금" 단일 | 환매·제재금·공표·운영제한의 복수 축 |
| 예외 | 누락 | 원격 섬·극지방 한시 예외 영역 표시 + 원문 확인 플래그 |
| 데이터 | 없음 | 본 저장소 CSV 컬럼과 매핑된 8개 필드 |
| 리뷰 지점 | 없음 | 4개 항목(주체 정의·기항 판정·예외 적용·재무 승인) 명시 |
| 출처 | 없음 | EUR-Lex 직접 링크 + 검토자·검토일자 |

---

## 4. 워크플로우 시사점

1. **AI 초벌은 출발점이며 결론이 아니다.** 속도는 유의미하게 단축되지만,
   근거 조문·적용범위·예외·리뷰 지점은 반드시 사람이 채워야 합니다.
2. **리뷰 지점(human review point)은 사전에 템플릿에 내장되어야 한다.**
   본 저장소의 `regulation_to_data_matrix.xlsx` 는 이 관점을 컬럼 수준으로
   고정해 두었습니다.
3. **출처·검토자·검토일자는 동일 블록에 남긴다.** 컴플라이언스 업무의 본질은
   정확성과 추적성이며, 이 세 가지가 누락되면 요약의 법적 활용도가 0 으로
   떨어집니다.
4. **변경이력 관리는 별도 체계가 필요하다.** 본 저장소는 학습 수준에서
   시연만 하고, 실무 환경에서는 버전 관리·승인 로그·원문 해시 저장이
   추가되어야 합니다.

---

## 메타

- 본 문서는 1건의 시연이며, 정확도·처리속도에 대한 정량 평가는 포함하지
  않습니다.
- 본 저장소 어느 곳에도 "n% 정확" 같은 정량 주장은 기재되어 있지 않습니다.
- 실제 EU ETS 적용은 Shipping Company 주체 정의·EEA 국가 업데이트·연도별
  시행세칙 등에 따라 달라지므로, 본 예시는 2026-04 작성 시점의 공개자료에
  근거한 학습용 참고 수준입니다.

_작성: 이정은 · 2026.04_
