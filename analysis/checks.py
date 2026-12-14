"""Data integrity checks. Run before anything else: python analysis/checks.py

1. Balance sheet: intangibles + PP&E + right-of-use + pension surplus + current assets = total assets.
2. Current liabilities: trade payables + current leases + other = total (other must be small and non-negative).
3. ROCE: our recomputation of Greggs' ROCE must match the reported figure to 0.1pp (FY2021-FY2025).
"""

from greggs import annual_metrics, load_annual


def main() -> int:
    a = load_annual()
    m = annual_metrics(a)
    failures = 0

    print("1. Balance sheet totals (intangibles + PP&E + ROU + pension surplus + current assets)")
    for fy, r in a.iterrows():
        calc = r.intangibles + r.ppe + r.right_of_use + r.pension_asset + r.total_current_assets
        gap = r.total_assets - calc
        status = "ok" if abs(gap) < 0.15 else "CHECK"
        failures += status != "ok"
        print(f"   FY{fy}: reported {r.total_assets:8.1f}  rebuilt {calc:8.1f}  gap {gap:5.1f}  {status}")

    print("\n2. Current liabilities: residual after payables and current leases (tax, provisions)")
    for fy, r in a.iterrows():
        other = r.total_current_liabilities - r.trade_payables - r.current_lease_liabilities
        status = "ok" if 0 <= other < 15 else "CHECK"
        failures += status != "ok"
        print(f"   FY{fy}: other current liabilities {other:5.1f}  {status}")

    print("\n3. ROCE reproduction vs Greggs' reported figure")
    for fy, r in m.iterrows():
        diff = r.roce_pct - r.reported_roce_pct
        status = "ok" if abs(diff) <= 0.1 else "CHECK"
        if fy != 2020:
            failures += status != "ok"
        print(f"   FY{fy}: computed {r.roce_pct:5.1f}%  reported {r.reported_roce_pct:5.1f}%  {status}")

    print(f"\n{failures} failure(s)")
    return failures


if __name__ == "__main__":
    raise SystemExit(main())
