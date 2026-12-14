"""Stage 1 (ex-ante): what could be known by 28 Feb 2026, before the FY2025 results.

Run: python analysis/stage1_ex_ante.py

Every loader is called with STAGE1_CUTOFF, so any document published after
28 Feb 2026 (including the FY2025 preliminary results) is filtered out in code,
not by hand. The script writes the prediction to outputs/stage1_prediction.json,
which Stage 2 then scores.
"""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from greggs import (
    OUT,
    STAGE1_CUTOFF,
    annual_metrics,
    fmt,
    incremental_roce,
    load_annual,
    load_halfyear,
    load_information_set,
    ltm_series,
    roce_bridge,
)

H2_PBT_SCENARIOS = {"bear": -0.10, "central": -0.05, "bull": 0.0}  # H2 2025 vs H2 2024
H2_OWNED_DEPRECIATION_UPLIFT = 1.05  # H2 2025 PP&E + intangible D&A vs H1 2025 run-rate


def forecast_fy2025(a, h, info):
    """Project FY2025 ROCE from H1 2025 actuals, the Jan 2026 trading update and capex guidance."""
    fy24 = a.loc[2024]
    h1_24, h1_25 = h.loc["H1 2024"], h.loc["H1 2025"]

    revenue = info["fy2025_total_sales"]  # known from the 8 Jan 2026 trading update
    h2_24_pbt = fy24.underlying_pbt - h1_24.underlying_pbt

    ce_fy24 = fy24.total_assets - fy24.total_current_liabilities
    ce_h1_25 = h1_25.total_assets - h1_25.total_current_liabilities
    h2_capex = info["fy2025_capex_guidance"] - h1_25.capex
    h2_owned_da = (h1_25.dep_ppe + h1_25.amortisation) * H2_OWNED_DEPRECIATION_UPLIFT
    # Simplifying assumption: leases, working capital and cash net of new borrowing held at June levels.
    ce_fy25 = ce_h1_25 + h2_capex - h2_owned_da
    avg_ce = (ce_fy24 + ce_fy25) / 2

    out = {
        "inputs": {
            "fy2025_revenue": revenue,
            "h1_2025_underlying_pbt": h1_25.underlying_pbt,
            "h2_2024_underlying_pbt": round(h2_24_pbt, 1),
            "capital_employed_fy2024": round(ce_fy24, 1),
            "capital_employed_h1_2025": round(ce_h1_25, 1),
            "h2_capex": round(h2_capex, 1),
            "h2_owned_depreciation": round(h2_owned_da, 1),
            "capital_employed_fy2025_forecast": round(ce_fy25, 1),
            "avg_capital_employed_fy2025_forecast": round(avg_ce, 1),
        },
        "scenarios": {},
    }
    for name, g in H2_PBT_SCENARIOS.items():
        pbt = h1_25.underlying_pbt + h2_24_pbt * (1 + g)
        out["scenarios"][name] = {
            "h2_pbt_growth_pct": 100 * g,
            "underlying_pbt": round(pbt, 1),
            "roce_pct": round(100 * pbt / avg_ce, 1),
            "pbt_margin_pct": round(100 * pbt / revenue, 2),
            "asset_turnover_x": round(revenue / avg_ce, 3),
        }
    return out


def charts(m, ltm):
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    yrs = [y for y in m.index if y >= 2021]
    x = [lbl.replace("LTM ", "") for lbl in ltm.index]
    ax[0].plot(x, ltm["roce_pct"], marker="o", color="#1f4e79")
    ax[0].axhline(20, ls="--", c="grey", lw=1)
    ax[0].set_title("Underlying ROCE, rolling 12 months (%)")
    ax[0].text(0, 20.15, "Greggs target ~20%", fontsize=8, color="grey")
    ax[1].plot(x, ltm["pbt_margin_pct"], marker="o", color="#c55a11", label="PBT margin (%)")
    ax1b = ax[1].twinx()
    ax1b.plot(x, ltm["asset_turnover_x"], marker="s", color="#548235", label="Asset turnover (x)")
    ax[1].set_title("ROCE = margin x asset turnover (rolling 12m)")
    ax[1].legend(loc="lower left", fontsize=8)
    ax1b.legend(loc="lower right", fontsize=8)
    ax[2].bar([str(y) for y in yrs], m.loc[yrs, "capex_pct_revenue"], color="#1f4e79", label="Capex % revenue")
    ax[2].plot([str(y) for y in yrs], m.loc[yrs, "da_pct_revenue"], marker="o", c="#c55a11", label="D&A % revenue")
    ax[2].set_title("Capex intensity vs depreciation (%)")
    ax[2].legend(fontsize=8)
    for a_ in ax[:2]:
        a_.tick_params(axis="x", labelrotation=45, labelsize=8)
    for a_ in ax:
        a_.spines[["top"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "charts" / "stage1_roce_drivers.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    lfl = m.loc[[y for y in yrs if y >= 2022], "lfl_company_pct"]
    rest = m.loc[lfl.index, "non_lfl_growth_pp"]
    xs = [str(y) for y in lfl.index]
    ax.bar(xs, lfl, label="Company-shop like-for-like", color="#548235")
    ax.bar(xs, rest, bottom=lfl, label="Everything else (new shops, franchise, other)", color="#1f4e79")
    ax.set_title("Revenue growth split (percentage points)")
    ax.legend(fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "charts" / "stage1_growth_split.png", dpi=150)
    plt.close(fig)


def main():
    a = load_annual(STAGE1_CUTOFF)
    h = load_halfyear(STAGE1_CUTOFF)
    info = load_information_set(STAGE1_CUTOFF)
    assert 2025 not in a.index, "FY2025 results leaked into Stage 1"
    print(f"Stage 1 information set: FY{a.index.min()}-FY{a.index.max()}, {', '.join(h.index)}; cut-off {STAGE1_CUTOFF.date()}")

    m = annual_metrics(a)
    ltm = ltm_series(a, h)
    m.pipe(fmt, 2).T.to_csv(OUT / "tables" / "stage1_annual_metrics.csv")
    ltm.pipe(fmt, 2).to_csv(OUT / "tables" / "stage1_ltm_roce.csv")

    bridges = [roce_bridge(m, 2022, 2024), roce_bridge(m, 2023, 2024)]
    # LTM bridge from FY2024 to LTM H1 2025: the latest signal before the FY2025 results
    ltm_m = ltm.rename(index={"FY2024": "a", "LTM H1 2025": "b"})
    bridges.append({**roce_bridge(ltm_m, "a", "b"), "from": "FY2024", "to": "LTM H1 2025"})

    inc = {
        "fy2022_to_fy2024_pct": round(incremental_roce(m, 2022, 2024), 1),
        "fy2022_to_ltm_h1_2025_pct": round(
            100
            * (ltm.loc["LTM H1 2025", "underlying_pbt"] - m.loc[2022, "underlying_pbt"])
            / (ltm.loc["LTM H1 2025", "avg_ce"] - m.loc[2022, "avg_capital_employed"]),
            1,
        ),
    }
    fc = forecast_fy2025(a, h, info)
    central = fc["scenarios"]["central"]
    fy24 = m.loc[2024]

    prediction = {
        "written_with_data_published_up_to": str(STAGE1_CUTOFF.date()),
        "hypothesis": (
            "Greggs' growth since 2022 has been funded mainly by capital-intensive expansion "
            "(new shops, supply-chain capacity) rather than by margin improvement, so returns "
            "on capital will fall as the new capital comes onto the balance sheet."
        ),
        "testable_predictions": {
            "P1_roce_falls": f"FY2025 underlying ROCE below FY2024's {fy24.roce_pct:.1f}%; central {central['roce_pct']}%, "
            f"range {fc['scenarios']['bear']['roce_pct']}%-{fc['scenarios']['bull']['roce_pct']}%",
            "P2_turnover_falls": f"FY2025 asset turnover below FY2024's {fy24.asset_turnover_x:.2f}x "
            f"(central {central['asset_turnover_x']}x)",
            "P3_no_margin_improvement": f"FY2025 PBT margin not above FY2024's {fy24.pbt_margin_pct:.2f}% "
            f"(central {central['pbt_margin_pct']}%)",
            "P4_capex_intensity": "FY2025 capex above 10% of revenue and above 2x owned-asset depreciation",
            "P5_turnover_is_main_driver": "Lower asset turnover explains more than half of the FY2024-FY2025 fall in ROCE",
        },
        "forecast": fc,
        "roce_bridges": bridges,
        "incremental_roce": inc,
    }
    (OUT / "stage1_prediction.json").write_text(json.dumps(prediction, indent=2, default=float))
    charts(m, ltm)

    cols = ["roce_pct", "pbt_margin_pct", "asset_turnover_x", "capex_pct_revenue", "capex_to_owned_depreciation_x",
            "revenue_growth_pct", "lfl_company_pct", "non_lfl_growth_pp", "ebitda_margin_pct", "da_pct_revenue"]
    print("\nAnnual metrics\n", m.loc[2021:, cols].round(2).T.to_string())
    print("\nRolling 12-month ROCE\n", ltm[["revenue", "underlying_pbt", "avg_ce", "roce_pct", "pbt_margin_pct", "asset_turnover_x"]].round(2).to_string())
    print("\nROCE bridges")
    for b in bridges:
        print(f"  {b['from']} -> {b['to']}: {b['roce_start_pct']:.1f}% -> {b['roce_end_pct']:.1f}% "
              f"({b['change_pp']:+.1f}pp) margin {b['margin_effect_pp']:+.1f}pp / turnover {b['turnover_effect_pp']:+.1f}pp")
    print("\nIncremental ROCE", inc)
    print("\nFY2025 forecast", json.dumps(fc, indent=1, default=float))


if __name__ == "__main__":
    main()
