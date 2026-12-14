"""Shared loading and metric functions for the Greggs capital-intensity analysis.

Everything here is deliberately simple arithmetic on reported figures. There are
only five usable annual observations (FY2021-FY2025), so the analysis relies on
accounting identities (ROCE = margin x asset turnover) rather than regressions.
"""

from __future__ import annotations

import math
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "outputs"

# Stage 1 may only use documents published on or before this date
# (the original project ran Jan-Feb 2026; FY2025 results came out 3 Mar 2026).
STAGE1_CUTOFF = pd.Timestamp("2026-02-28")

FY2019_CLOSING_CE = 576.8  # Greggs ROCE reconciliation, FY2021 preliminary results


def load_annual(cutoff: pd.Timestamp | None = None) -> pd.DataFrame:
    df = pd.read_csv(DATA / "greggs_annual.csv", parse_dates=["period_end", "source_published"])
    if cutoff is not None:
        df = df[df["source_published"] <= cutoff]
    return df.set_index("fiscal_year").sort_index()


def load_halfyear(cutoff: pd.Timestamp | None = None) -> pd.DataFrame:
    df = pd.read_csv(DATA / "greggs_halfyear.csv", parse_dates=["period_end", "source_published"])
    if cutoff is not None:
        df = df[df["source_published"] <= cutoff]
    return df.set_index("period").sort_index()


def load_information_set(cutoff: pd.Timestamp | None = None) -> pd.Series:
    df = pd.read_csv(DATA / "stage1_information_set.csv", parse_dates=["source_published"])
    if cutoff is not None:
        df = df[df["source_published"] <= cutoff]
    return df.set_index("item")["value"]


# ---------------------------------------------------------------- annual metrics

def annual_metrics(a: pd.DataFrame) -> pd.DataFrame:
    """Return a table of ratios for each fiscal year in `a`."""
    m = pd.DataFrame(index=a.index)
    ce = a["total_assets"] - a["total_current_liabilities"]
    opening = ce.shift(1)
    if a.index.min() == 2020:
        opening.loc[2020] = FY2019_CLOSING_CE
    m["capital_employed"] = ce
    m["avg_capital_employed"] = (opening + ce) / 2
    m["revenue"] = a["revenue"]
    m["underlying_pbt"] = a["underlying_pbt"]
    m["roce_pct"] = 100 * a["underlying_pbt"] / m["avg_capital_employed"]
    m["pbt_margin_pct"] = 100 * a["underlying_pbt"] / a["revenue"]
    m["asset_turnover_x"] = a["revenue"] / m["avg_capital_employed"]
    m["op_margin_pct"] = 100 * a["underlying_operating_profit"] / a["revenue"]

    da = a["dep_ppe"] + a["dep_rou"] + a["amortisation"]
    m["ebitda_margin_pct"] = 100 * (a["underlying_operating_profit"] + da) / a["revenue"]
    m["da_pct_revenue"] = 100 * da / a["revenue"]
    m["capex"] = a["capex"]
    m["capex_pct_revenue"] = 100 * a["capex"] / a["revenue"]
    m["capex_to_owned_depreciation_x"] = a["capex"] / (a["dep_ppe"] + a["amortisation"])

    m["revenue_growth_pct"] = 100 * a["revenue"].pct_change()
    if a.index.min() == 2020:
        m.loc[2020, "revenue_growth_pct"] = 100 * (811.3 / 1167.9 - 1)
    m["lfl_company_pct"] = a["lfl_company_pct"]
    # Growth not explained by company-shop LFL: new shops, franchise, wholesale, delivery.
    # Approximate (LFL is measured on company-managed shops only) but directionally robust.
    m["non_lfl_growth_pp"] = m["revenue_growth_pct"] - m["lfl_company_pct"]
    m["shops_year_end"] = a["shops_year_end"]
    m["revenue_per_shop_k"] = 1000 * a["revenue"] / a["shops_year_end"]

    nwc = a["inventories"] + a["receivables"] - a["trade_payables"]
    m["trade_working_capital"] = nwc
    m["trade_wc_pct_revenue"] = 100 * nwc / a["revenue"]
    m["fcf_after_leases"] = a["operating_cash_flow"] - a["lease_principal_repaid"] - a["capex"]
    m["reported_roce_pct"] = a["reported_roce_pct"]
    return m


def roce_bridge(m: pd.DataFrame, start: int, end: int) -> dict:
    """Split the change in ROCE between two years into margin and turnover effects.

    Uses the log identity ln(ROCE) = ln(margin) + ln(turnover), so the two shares
    add up to 100% exactly with no interaction term. Shares are then applied to the
    percentage-point change to give an additive bridge.
    """
    r0, r1 = m.loc[start, "roce_pct"], m.loc[end, "roce_pct"]
    dl_total = math.log(r1 / r0)
    dl_margin = math.log(m.loc[end, "pbt_margin_pct"] / m.loc[start, "pbt_margin_pct"])
    dl_turn = math.log(m.loc[end, "asset_turnover_x"] / m.loc[start, "asset_turnover_x"])
    change = r1 - r0
    return {
        "from": start,
        "to": end,
        "roce_start_pct": r0,
        "roce_end_pct": r1,
        "change_pp": change,
        "margin_effect_pp": change * dl_margin / dl_total,
        "turnover_effect_pp": change * dl_turn / dl_total,
        "margin_share_pct": 100 * dl_margin / dl_total,
        "turnover_share_pct": 100 * dl_turn / dl_total,
    }


def incremental_roce(m: pd.DataFrame, start: int, end: int) -> float:
    """Return on the extra capital: change in PBT / change in average capital employed."""
    d_pbt = m.loc[end, "underlying_pbt"] - m.loc[start, "underlying_pbt"]
    d_ce = m.loc[end, "avg_capital_employed"] - m.loc[start, "avg_capital_employed"]
    return 100 * d_pbt / d_ce


# ------------------------------------------------------------ half-year (LTM) series

def ltm_series(a: pd.DataFrame, h: pd.DataFrame) -> pd.DataFrame:
    """Build last-twelve-months ROCE at every half-year and year end.

    LTM at H1 of year t = FY(t-1) - H1(t-1) + H1(t). Average capital employed uses the
    three balance sheets spanning the 12 months (start, middle, end), which smooths
    the seasonal swing in cash and payables. This gives roughly twice as many
    observations as the annual data, but they overlap, so they are used to read the
    trend, not to run significance tests.
    """
    ce_points = {}
    for fy, row in a.iterrows():
        ce_points[pd.Timestamp(row["period_end"])] = row["total_assets"] - row["total_current_liabilities"]
    ce_points[pd.Timestamp("2019-12-28")] = FY2019_CLOSING_CE
    for p, row in h.iterrows():
        ce_points[pd.Timestamp(row["period_end"])] = row["total_assets"] - row["total_current_liabilities"]
    ce = pd.Series(ce_points).sort_index()

    rows = []
    cols = ["revenue", "underlying_pbt", "capex"]
    for fy in a.index:
        h1_key = f"H1 {fy}"
        # Year-end LTM = the fiscal year itself
        end = pd.Timestamp(a.loc[fy, "period_end"])
        if h1_key in h.index:
            mid = pd.Timestamp(h.loc[h1_key, "period_end"])
            start_candidates = ce.index[ce.index < mid - pd.Timedelta(days=150)]
            start = start_candidates.max()
            avg = (ce[start] + ce[mid] + ce[end]) / 3
            rows.append({"label": f"FY{fy}", "period_end": end, **{c: a.loc[fy, c] for c in cols}, "avg_ce": avg})
        # H1 LTM of the following year
        nxt = f"H1 {fy + 1}"
        if nxt in h.index and h1_key in h.index:
            vals = {c: a.loc[fy, c] - h.loc[h1_key, c] + h.loc[nxt, c] for c in cols}
            mid = end
            e = pd.Timestamp(h.loc[nxt, "period_end"])
            s = pd.Timestamp(h.loc[h1_key, "period_end"])
            avg = (ce[s] + ce[mid] + ce[e]) / 3
            rows.append({"label": f"LTM {nxt}", "period_end": e, **vals, "avg_ce": avg})
    out = pd.DataFrame(rows).set_index("label")
    out["roce_pct"] = 100 * out["underlying_pbt"] / out["avg_ce"]
    out["pbt_margin_pct"] = 100 * out["underlying_pbt"] / out["revenue"]
    out["asset_turnover_x"] = out["revenue"] / out["avg_ce"]
    out["capex_pct_revenue"] = 100 * out["capex"] / out["revenue"]
    return out.sort_values("period_end")


def fmt(df: pd.DataFrame, dp: int = 1) -> pd.DataFrame:
    num = df.select_dtypes("number").columns
    return df.assign(**{c: df[c].round(dp) for c in num})


def margin_bridge(a: pd.DataFrame, start: int, end: int) -> dict:
    """Split the change in PBT margin into EBITDA margin, D&A and net finance cost.

    PBT margin = EBITDA margin - D&A % revenue - net finance cost % revenue.
    D&A and finance cost are where new capital shows up in the P&L, so this
    separates 'operating squeeze' from 'cost of the capital programme'.
    """
    def parts(y):
        r = a.loc[y]
        da = r.dep_ppe + r.dep_rou + r.amortisation
        fin = r.underlying_operating_profit - r.underlying_pbt
        return {
            "ebitda_pct": 100 * (r.underlying_operating_profit + da) / r.revenue,
            "da_pct": 100 * da / r.revenue,
            "finance_pct": 100 * fin / r.revenue,
            "pbt_pct": 100 * r.underlying_pbt / r.revenue,
        }
    p0, p1 = parts(start), parts(end)
    d_pbt = p1["pbt_pct"] - p0["pbt_pct"]
    out = {
        "from": start, "to": end, "pbt_margin_change_pp": d_pbt,
        "ebitda_contribution_pp": p1["ebitda_pct"] - p0["ebitda_pct"],
        "da_contribution_pp": -(p1["da_pct"] - p0["da_pct"]),
        "finance_contribution_pp": -(p1["finance_pct"] - p0["finance_pct"]),
    }
    for k in ["ebitda", "da", "finance"]:
        out[f"{k}_share_pct"] = 100 * out[f"{k}_contribution_pp"] / d_pbt
    return out
