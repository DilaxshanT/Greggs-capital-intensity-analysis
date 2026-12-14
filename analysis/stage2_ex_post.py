"""Stage 2 (ex-post): score the Stage 1 prediction against the FY2025 results (published 3 Mar 2026).

Run: python analysis/stage1_ex_ante.py && python analysis/stage2_ex_post.py
"""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from greggs import OUT, annual_metrics, fmt, incremental_roce, load_annual, load_halfyear, ltm_series, margin_bridge, roce_bridge


def main():
    pred = json.loads((OUT / "stage1_prediction.json").read_text())
    a = load_annual()
    h = load_halfyear()
    m = annual_metrics(a)
    ltm = ltm_series(a, h)
    m.pipe(fmt, 2).T.to_csv(OUT / "tables" / "stage2_annual_metrics.csv")
    ltm.pipe(fmt, 2).to_csv(OUT / "tables" / "stage2_ltm_roce.csv")

    fy24, fy25 = m.loc[2024], m.loc[2025]
    sc = pred["forecast"]["scenarios"]
    b2425 = roce_bridge(m, 2024, 2025)
    b2225 = roce_bridge(m, 2022, 2025)
    b2125 = roce_bridge(m, 2021, 2025)

    scorecard = [
        {
            "prediction": "P1 ROCE falls below FY2024",
            "predicted": f"{sc['central']['roce_pct']}% (range {sc['bear']['roce_pct']}-{sc['bull']['roce_pct']}%)",
            "actual": f"{fy25.roce_pct:.1f}%",
            "result": "Correct" if fy25.roce_pct < fy24.roce_pct else "Wrong",
            "in_range": bool(sc["bear"]["roce_pct"] <= round(fy25.roce_pct, 1) <= sc["bull"]["roce_pct"]),
        },
        {
            "prediction": "P2 Asset turnover falls",
            "predicted": f"{sc['central']['asset_turnover_x']}x",
            "actual": f"{fy25.asset_turnover_x:.3f}x (FY2024 {fy24.asset_turnover_x:.3f}x)",
            "result": "Correct" if fy25.asset_turnover_x < fy24.asset_turnover_x else "Wrong",
        },
        {
            "prediction": "P3 No margin improvement",
            "predicted": f"{sc['central']['pbt_margin_pct']}%",
            "actual": f"{fy25.pbt_margin_pct:.2f}% (FY2024 {fy24.pbt_margin_pct:.2f}%)",
            "result": "Correct" if fy25.pbt_margin_pct <= fy24.pbt_margin_pct else "Wrong",
        },
        {
            "prediction": "P4 Capex >10% of revenue and >2x owned depreciation",
            "predicted": ">10% and >2x",
            "actual": f"{fy25.capex_pct_revenue:.1f}% and {fy25.capex_to_owned_depreciation_x:.1f}x",
            "result": "Correct" if fy25.capex_pct_revenue > 10 and fy25.capex_to_owned_depreciation_x > 2 else "Wrong",
        },
        {
            "prediction": "P5 Lower turnover is the main driver of the FY2025 fall",
            "predicted": ">50% of the fall from turnover",
            "actual": f"turnover {b2425['turnover_share_pct']:.0f}%, margin {b2425['margin_share_pct']:.0f}%",
            "result": "Correct" if b2425["turnover_share_pct"] > 50 else "Wrong",
        },
    ]

    # Second level: how much of the margin effect is the P&L cost of the new capital?
    mb2425 = margin_bridge(a, 2024, 2025)
    mb2225 = margin_bridge(a, 2022, 2025)
    margin_pp = b2425["margin_effect_pp"]
    capital_linked = {
        "turnover_pp": b2425["turnover_effect_pp"],
        "depreciation_pp": margin_pp * mb2425["da_share_pct"] / 100,
        "finance_cost_pp": margin_pp * mb2425["finance_share_pct"] / 100,
        "operating_ebitda_pp": margin_pp * mb2425["ebitda_share_pct"] / 100,
    }
    capital_linked["capital_linked_total_pp"] = (
        capital_linked["turnover_pp"] + capital_linked["depreciation_pp"] + capital_linked["finance_cost_pp"]
    )
    capital_linked["capital_linked_share_pct"] = 100 * capital_linked["capital_linked_total_pp"] / b2425["change_pp"]

    result = {
        "scorecard": scorecard,
        "margin_bridges": [mb2425, mb2225],
        "fy2025_roce_fall_full_split_pp": capital_linked,
        "bridges": [b2425, b2225, b2125],
        "incremental_roce_fy2022_to_fy2025_pct": round(incremental_roce(m, 2022, 2025), 1),
        "incremental_roce_fy2024_to_fy2025_pct": round(incremental_roce(m, 2024, 2025), 1),
        "capital_employed_forecast_vs_actual": {
            "forecast": pred["forecast"]["inputs"]["capital_employed_fy2025_forecast"],
            "actual": round(fy25.capital_employed, 1),
        },
        "pbt_central_forecast_vs_actual": {"forecast": sc["central"]["underlying_pbt"], "actual": fy25.underlying_pbt},
    }
    (OUT / "stage2_scorecard.json").write_text(json.dumps(result, indent=2, default=float))

    # Chart: ROCE bridge FY2024 -> FY2025, four causes
    fig, ax = plt.subplots(figsize=(9, 4.2))
    steps = [("FY2024\nROCE", fy24.roce_pct), ("Lower asset\nturnover", capital_linked["turnover_pp"]),
             ("Depreciation of\nnew assets", capital_linked["depreciation_pp"]),
             ("Finance\ncosts", capital_linked["finance_cost_pp"]),
             ("Operating squeeze\n(EBITDA margin)", capital_linked["operating_ebitda_pp"]), ("FY2025\nROCE", fy25.roce_pct)]
    level = fy24.roce_pct
    for i, (lbl, v) in enumerate(steps):
        if i in (0, len(steps) - 1):
            ax.bar(lbl, v, color="#1f4e79")
            ax.text(i, v + 0.2, f"{v:.1f}%", ha="center", fontsize=9)
        else:
            colour = "#c55a11" if i == 4 else "#7f7f7f"
            ax.bar(lbl, -v, bottom=level + v, color=colour)
            ax.text(i, level + 0.2, f"{v:+.1f}", ha="center", fontsize=9)
            level += v
    ax.set_title(f"FY2025 ROCE fall: {capital_linked['capital_linked_share_pct']:.0f}% linked to the capital programme (grey), rest operating squeeze (orange)", fontsize=10)
    ax.set_ylim(0, 23)
    ax.tick_params(axis="x", labelsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "charts" / "stage2_roce_bridge.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4))
    x = [lbl.replace("LTM ", "") for lbl in ltm.index]
    ax.plot(x, ltm["roce_pct"], marker="o", c="#1f4e79", label="Actual (rolling 12m)")
    ax.errorbar([x[-1]], [sc["central"]["roce_pct"]],
                yerr=[[sc["central"]["roce_pct"] - sc["bear"]["roce_pct"]], [sc["bull"]["roce_pct"] - sc["central"]["roce_pct"]]],
                fmt="D", c="#c55a11", capsize=5, label="Stage 1 forecast (Greggs basis)")
    ax.scatter([x[-1]], [fy25.roce_pct], marker="*", s=150, c="black", zorder=5, label="FY2025 reported (Greggs basis)")
    ax.axhline(20, ls="--", c="grey", lw=1)
    ax.set_title("Underlying ROCE: Stage 1 forecast vs outcome (%)")
    ax.legend(fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "charts" / "stage2_forecast_vs_actual.png", dpi=150)
    plt.close(fig)

    print("Scorecard")
    for s in scorecard:
        print(f"  {s['result']:7} {s['prediction']}: predicted {s['predicted']}, actual {s['actual']}")
    print("\nBridges")
    for b in result["bridges"]:
        print(f"  FY{b['from']} -> FY{b['to']}: {b['roce_start_pct']:.1f}% -> {b['roce_end_pct']:.1f}% ({b['change_pp']:+.1f}pp): "
              f"margin {b['margin_effect_pp']:+.1f}pp ({b['margin_share_pct']:.0f}%), turnover {b['turnover_effect_pp']:+.1f}pp ({b['turnover_share_pct']:.0f}%)")
    print("\nMargin bridges (pp of revenue)")
    for mb in result["margin_bridges"]:
        print(f"  FY{mb['from']} -> FY{mb['to']}: PBT margin {mb['pbt_margin_change_pp']:+.2f}pp = EBITDA {mb['ebitda_contribution_pp']:+.2f} "
              f"+ D&A {mb['da_contribution_pp']:+.2f} + finance {mb['finance_contribution_pp']:+.2f}")
    print("\nFY2025 ROCE fall, full split (pp):", {k: round(v, 2) for k, v in capital_linked.items()})
    print("\nIncremental ROCE FY2022->FY2025:", result["incremental_roce_fy2022_to_fy2025_pct"], "%")
    print("CE forecast vs actual:", result["capital_employed_forecast_vs_actual"])
    cols = ["pbt_margin_pct", "op_margin_pct", "ebitda_margin_pct", "da_pct_revenue", "asset_turnover_x", "capex_pct_revenue",
            "revenue_growth_pct", "lfl_company_pct", "non_lfl_growth_pp", "revenue_per_shop_k", "trade_wc_pct_revenue", "fcf_after_leases"]
    print(m.loc[2021:, cols].round(2).T.to_string())


if __name__ == "__main__":
    main()
