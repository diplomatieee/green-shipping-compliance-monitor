"""
emissions_analysis.py
---------------------
`data/sample_vessel_emissions.csv` 를 읽어 아래 네 산출물을 생성합니다.

  1) results/monthly_co2_trend.png        — 월별 CO2 배출량 추이(연료별 스택)
  2) results/vessel_efficiency_ranking.png — 선박별 평균 효율 대리지표 랭킹
  3) results/route_risk_heatmap.png        — 항로 × 연료별 High Risk 비율 히트맵
  4) results/analysis_summary.xlsx         — overview / by_fuel / by_vessel /
                                              by_route / insight 시트 요약

왜 이 네 개인가
---------------
- 월별 CO2 추이: 지속가능경영보고서·내부 감축 로드맵 대비 실적 추적의
  표준 형태. EU MRV(Regulation 2015/757)·ETS 분기 누적과도 구조가 맞닿음.
- 선박 효율 랭킹: SEEMP Part III(MEPC.346(78)) 의 개선조치 대상 선박
  우선순위 선정 관점. 실제로는 공식 CII 등급이 기준이 되어야 함.
- 항로 × 연료 히트맵: 어느 노선·연료 조합이 리스크 배출을 누적시키는지
  확인. 대체연료·로테이션 변경 검토의 출발 자료.
- 요약 엑셀: 실무·경영진·투자자 모두가 바로 열어볼 수 있는 한 장짜리
  피벗. insight 시트에는 관찰된 패턴과 직무적 제언을 텍스트로 요약.

한계
----
본 스크립트는 합성 데이터를 대상으로 하며, efficiency_index 는 IMO CII
공식이 아닌 학습용 단순 대리지표입니다. 실제 현업에 적용하려면
MEPC.354(78) 및 후속 결의문의 보정계수·등급 경계·연도별 감축률을 반영하고,
MRV 검증자 승인·내부 통제를 거쳐야 합니다.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib
import pandas as pd
from openpyxl.styles import Alignment

# 한글 폰트 깨짐 방지 - 사용 가능한 폰트 중 한글 지원 가능한 것을 우선 지정
matplotlib.rcParams["font.family"] = ["DejaVu Sans"]
matplotlib.rcParams["axes.unicode_minus"] = False

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "sample_vessel_emissions.csv"
OUT_DIR = ROOT / "results"
OUT_DIR.mkdir(exist_ok=True)


def load():
    df = pd.read_csv(DATA, parse_dates=["voyage_date"])
    df["month"] = df["voyage_date"].dt.to_period("M").astype(str)
    return df


# 공통 색상 — 색맹 접근성 고려한 blue / amber / teal-green 팔레트
FUEL_COLORS = {"VLSFO": "#2f5b9a", "MGO": "#d99b2e", "LNG": "#3f8f6b"}

# 공통 캡션
DISCLAIMER = (
    "Source: synthetic data (learning portfolio). Not an official CII or MRV report."
)


def _add_footnote(fig, text: str = DISCLAIMER) -> None:
    fig.text(
        0.99, 0.01, text,
        ha="right", va="bottom",
        fontsize=8, color="#666",
        style="italic",
    )


# ---------- (1) Monthly CO2 Trend (fuel stacked) ----------
def plot_monthly_co2(df: pd.DataFrame) -> Path:
    pivot = (
        df.pivot_table(
            index="month",
            columns="fuel_type",
            values="co2_emission_mt",
            aggfunc="sum",
            fill_value=0,
        )
        .sort_index()
    )
    fig, ax = plt.subplots(figsize=(10, 5.2))
    order = [c for c in ["VLSFO", "MGO", "LNG"] if c in pivot.columns]
    pivot[order].plot(
        kind="bar",
        stacked=True,
        ax=ax,
        color=[FUEL_COLORS[c] for c in order],
        width=0.75,
        edgecolor="white",
        linewidth=0.4,
    )
    ax.set_title(
        "Monthly CO\u2082 Emissions by Fuel Type",
        fontsize=13, pad=26, loc="left", fontweight="bold",
    )
    ax.text(
        0.0, 1.02,
        "PCTC synthetic fleet · 2025 · 167 voyages",
        transform=ax.transAxes, fontsize=10, color="#555",
    )
    ax.set_xlabel("Month (YYYY-MM)")
    ax.set_ylabel("CO\u2082 emissions (metric tons)")
    ax.legend(title="Fuel", loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.xticks(rotation=45, ha="right")
    # 총합 라벨 (스택 위)
    totals = pivot[order].sum(axis=1)
    for i, v in enumerate(totals):
        ax.text(i, v + totals.max() * 0.015, f"{v:,.0f}",
                ha="center", va="bottom", fontsize=8, color="#333")
    _add_footnote(fig)
    plt.tight_layout(rect=(0, 0.03, 1, 1))
    out = OUT_DIR / "monthly_co2_trend.png"
    plt.savefig(out, dpi=140)
    plt.close()
    return out


# ---------- (2) Vessel Efficiency Ranking ----------
def plot_vessel_ranking(df: pd.DataFrame) -> Path:
    agg = (
        df.groupby(["vessel_name", "fuel_type", "built_year"])["efficiency_index"]
        .mean()
        .reset_index()
        .sort_values("efficiency_index", ascending=True)
    )
    colors = agg["fuel_type"].map(FUEL_COLORS)

    fig, ax = plt.subplots(figsize=(10, 6.3))
    labels = agg["vessel_name"] + "  (" + agg["built_year"].astype(str) + ", " + agg["fuel_type"] + ")"
    bars = ax.barh(
        labels,
        agg["efficiency_index"],
        color=colors,
        edgecolor="white",
    )
    for bar, val in zip(bars, agg["efficiency_index"]):
        ax.text(val + 0.05, bar.get_y() + bar.get_height() / 2,
                f"{val:.2f}", va="center", fontsize=9, color="#333")

    ax.set_title(
        "Vessel Efficiency Ranking — lower is better",
        fontsize=13, pad=26, loc="left", fontweight="bold",
    )
    ax.text(
        0.0, 1.02,
        "Proxy metric · NOT an official IMO CII rating",
        transform=ax.transAxes, fontsize=10, color="#555",
    )
    ax.set_xlabel(
        "Avg. efficiency_index  =  CO\u2082 / (DWT \u00d7 distance) \u00d7 1e6  "
        "(learning proxy)"
    )
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    from matplotlib.patches import Patch
    legend_elements = [Patch(facecolor=FUEL_COLORS[f], label=f) for f in ["VLSFO", "MGO", "LNG"]]
    ax.legend(handles=legend_elements, title="Fuel", loc="lower right", frameon=False)
    _add_footnote(fig)
    plt.tight_layout(rect=(0, 0.03, 1, 1))
    out = OUT_DIR / "vessel_efficiency_ranking.png"
    plt.savefig(out, dpi=140)
    plt.close()
    return out


# ---------- (3) Route × Fuel High-Risk Heatmap ----------
def plot_route_risk(df: pd.DataFrame) -> Path:
    risk = df.assign(is_high=(df["regulation_flag"] == "High Risk").astype(int))
    pivot = risk.pivot_table(
        index="route",
        columns="fuel_type",
        values="is_high",
        aggfunc="mean",
    ) * 100  # percentage

    fig, ax = plt.subplots(figsize=(9.2, 6.2))
    im = ax.imshow(pivot.values, aspect="auto", cmap="YlOrRd", vmin=0, vmax=100)
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels(pivot.columns)
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index)
    ax.set_title(
        "High-Risk Voyage Share by Route \u00d7 Fuel",
        fontsize=13, pad=26, loc="left", fontweight="bold",
    )
    ax.text(
        0.0, 1.02,
        "Share (%) of voyages flagged 'High Risk' within each route \u00d7 fuel combination",
        transform=ax.transAxes, fontsize=10, color="#555",
    )

    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            val = pivot.values[i, j]
            label = "\u2014" if pd.isna(val) else f"{val:.0f}%"
            color = "white" if (not pd.isna(val) and val > 55) else "#222"
            ax.text(j, i, label, ha="center", va="center",
                    color=color, fontsize=10, fontweight="bold")

    cbar = fig.colorbar(im, ax=ax, shrink=0.8)
    cbar.set_label("High-risk voyage share (%)")
    cbar.outline.set_visible(False)
    _add_footnote(fig)
    plt.tight_layout(rect=(0, 0.03, 1, 1))
    out = OUT_DIR / "route_risk_heatmap.png"
    plt.savefig(out, dpi=140)
    plt.close()
    return out


# ---------- (4) Summary pivot xlsx ----------
def export_summary(df: pd.DataFrame) -> Path:
    out = OUT_DIR / "analysis_summary.xlsx"
    with pd.ExcelWriter(out, engine="openpyxl") as xw:
        # Sheet 1: overview
        overview = pd.DataFrame({
            "metric": [
                "Total voyages",
                "Total CO2 (MT)",
                "Total fuel (MT)",
                "Vessels tracked",
                "Routes",
                "Months covered",
                "High-Risk voyages",
                "Attention voyages",
                "Normal voyages",
                "EU port-call voyages",
            ],
            "value": [
                len(df),
                round(df["co2_emission_mt"].sum(), 1),
                round(df["fuel_consumption_mt"].sum(), 1),
                df["vessel_id"].nunique(),
                df["route"].nunique(),
                df["voyage_date"].dt.to_period("M").nunique(),
                int((df["regulation_flag"] == "High Risk").sum()),
                int((df["regulation_flag"] == "Attention").sum()),
                int((df["regulation_flag"] == "Normal").sum()),
                int(df["eu_port_call"].sum()),
            ],
        })
        overview.to_excel(xw, sheet_name="overview", index=False)

        # Sheet 2: by fuel
        by_fuel = (
            df.groupby("fuel_type")
            .agg(
                voyages=("voyage_id", "count"),
                fuel_mt=("fuel_consumption_mt", "sum"),
                co2_mt=("co2_emission_mt", "sum"),
                avg_eff=("efficiency_index", "mean"),
            )
            .round(2)
            .reset_index()
        )
        by_fuel.to_excel(xw, sheet_name="by_fuel", index=False)

        # Sheet 3: by vessel
        by_vessel = (
            df.groupby(["vessel_id", "vessel_name", "built_year", "fuel_type", "dwt"])
            .agg(
                voyages=("voyage_id", "count"),
                total_co2_mt=("co2_emission_mt", "sum"),
                avg_efficiency=("efficiency_index", "mean"),
                high_risk_share=(
                    "regulation_flag",
                    lambda s: round((s == "High Risk").mean() * 100, 1),
                ),
            )
            .sort_values("avg_efficiency")
            .round(2)
            .reset_index()
        )
        by_vessel.to_excel(xw, sheet_name="by_vessel", index=False)

        # Sheet 4: by route
        by_route = (
            df.groupby(["route", "eu_port_call"])
            .agg(
                voyages=("voyage_id", "count"),
                total_co2_mt=("co2_emission_mt", "sum"),
                avg_efficiency=("efficiency_index", "mean"),
                high_risk_share=(
                    "regulation_flag",
                    lambda s: round((s == "High Risk").mean() * 100, 1),
                ),
            )
            .sort_values("avg_efficiency")
            .round(2)
            .reset_index()
        )
        by_route.to_excel(xw, sheet_name="by_route", index=False)

        # Sheet 5: insight — 관찰된 패턴과 직무적 제언 (Gemini 조언 반영)
        total_voyages = len(df)
        total_co2 = df["co2_emission_mt"].sum()
        high_risk_share = (df["regulation_flag"] == "High Risk").mean() * 100
        eu_voyages = int(df["eu_port_call"].sum())
        eu_co2 = df.loc[df["eu_port_call"], "co2_emission_mt"].sum()
        lng_high_risk = (
            (df.loc[df["fuel_type"] == "LNG", "regulation_flag"] == "High Risk").mean() * 100
            if (df["fuel_type"] == "LNG").any() else 0
        )
        vlsfo_high_risk = (
            (df.loc[df["fuel_type"] == "VLSFO", "regulation_flag"] == "High Risk").mean() * 100
            if (df["fuel_type"] == "VLSFO").any() else 0
        )

        insight = pd.DataFrame({
            "section": [
                "관찰 1 — 연료·선령 구조",
                "관찰 2 — EU 기항 노출도",
                "관찰 3 — 항로별 리스크 분포",
                "직무적 제언 1",
                "직무적 제언 2",
                "직무적 제언 3",
                "한계 명시",
            ],
            "finding": [
                (
                    f"LNG 연료 신조선(2022~2024년 건조)의 High Risk 비율은 "
                    f"{lng_high_risk:.1f}%, VLSFO 노후선(2011~2015년 건조)은 "
                    f"{vlsfo_high_risk:.1f}%로, 연료·선령 조합에 따라 효율 대리지표 "
                    f"분포가 뚜렷이 갈립니다."
                ),
                (
                    f"총 {total_voyages}항차 중 {eu_voyages}항차({eu_voyages/total_voyages*100:.1f}%)가 "
                    f"EU 기항이며, EU 관련 CO2 배출량은 약 {eu_co2:,.0f} MT입니다. "
                    f"EU ETS 단계적 확대(2024년 40% → 2025년 70% → 2026년 100%)에 따라 "
                    f"선대 전체 비용 구조에 즉시 영향이 반영됩니다."
                ),
                (
                    f"전체 High Risk 비율은 {high_risk_share:.1f}%이며, 장거리 유럽 노선과 "
                    f"VLSFO 조합에서 특히 집중되는 경향이 관찰됩니다. "
                    f"route_risk_heatmap.png 참조."
                ),
                (
                    "VLSFO 노후선 중심의 개선조치(속도 최적화·루트 조정·SEEMP Part III "
                    "개선계획) 우선순위 수립이 단기 대응으로 유효합니다."
                ),
                (
                    "EU 기항 비중이 높으므로 EU ETS 예상 EUA 부담을 선대·연료·노선별로 "
                    "세분화해 재무·운항 부서와 공유하는 고정 보고 체계가 필요합니다."
                ),
                (
                    "FuelEU Maritime(Well-to-Wake 기준) 도입에 대비해 LNG 대체연료 "
                    "전환 시나리오를 현행 분석 파이프라인에 추가 계산 모듈로 "
                    "편입하는 것이 중장기 과제입니다."
                ),
                (
                    "본 분석은 합성 데이터와 학습용 대리지표(efficiency_index) 기반이며, "
                    "공식 IMO CII 등급·EU 공식 EUA 산정과 일치하지 않습니다. "
                    "실무 적용 시 공식 산식·MRV 검증자 승인·담당자 결재가 필요합니다."
                ),
            ],
        })
        insight.to_excel(xw, sheet_name="insight", index=False)

        # insight 시트 컬럼 폭 조정
        ws = xw.sheets["insight"]
        ws.column_dimensions["A"].width = 24
        ws.column_dimensions["B"].width = 110
        for row_idx in range(2, len(insight) + 2):
            ws.cell(row=row_idx, column=2).alignment = Alignment(
                wrap_text=True, vertical="top"
            )
            ws.row_dimensions[row_idx].height = 60
    return out


def main():
    df = load()
    p1 = plot_monthly_co2(df)
    p2 = plot_vessel_ranking(df)
    p3 = plot_route_risk(df)
    p4 = export_summary(df)
    print("=== 생성된 산출물 ===")
    for p in (p1, p2, p3, p4):
        print(f"  - {p.relative_to(ROOT)}")

    print("\n=== 핵심 숫자 (합성 데이터 기준) ===")
    print(f"  총 항차: {len(df)}")
    print(f"  총 CO2 배출량: {df['co2_emission_mt'].sum():,.1f} MT")
    print(f"  High Risk 비율: {(df['regulation_flag']=='High Risk').mean()*100:.1f}%")
    print(f"  EU 기항 항차: {int(df['eu_port_call'].sum())}건")


if __name__ == "__main__":
    main()
