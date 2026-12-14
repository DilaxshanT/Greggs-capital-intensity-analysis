"""Build model/greggs_model.xlsx from the CSVs in data/. All analysis cells are live formulas.

Run: python analysis/build_excel.py
Colour code: blue = hard-coded input from Greggs filings, black = formula,
green = link to another sheet, yellow fill = forecast assumption you can change.
"""


import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from greggs import DATA, FY2019_CLOSING_CE, ROOT

FONT = "Arial"
BLUE = Font(name=FONT, color="0000FF")
BLACK = Font(name=FONT)
GREEN = Font(name=FONT, color="008000")
BOLD = Font(name=FONT, bold=True)
TITLE = Font(name=FONT, bold=True, size=14)
HEAD = Font(name=FONT, bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor="1F4E79")
STAGE2_FILL = PatternFill("solid", fgColor="7F7F7F")
YELLOW = PatternFill("solid", fgColor="FFFF00")
SECTION = PatternFill("solid", fgColor="DDEBF7")
THIN = Border(bottom=Side(style="thin", color="999999"))

GBP = '#,##0.0;(#,##0.0);"-"'
PCT = '0.0%;(0.0%);"-"'
PCT2 = '0.00%;(0.00%);"-"'
MULT = '0.00"x"'
PP = '+0.00"pp";-0.00"pp";"-"'
INT = '#,##0;(#,##0);"-"'

YEARS = [2020, 2021, 2022, 2023, 2024, 2025]
YCOL = {y: get_column_letter(3 + i) for i, y in enumerate(YEARS)}  # C..H
YCOL[2019] = "B"
HALVES = ["H1 2021", "H1 2022", "H1 2023", "H1 2024", "H1 2025"]
HCOL = {p: get_column_letter(3 + i) for i, p in enumerate(HALVES)}  # C..G

SOURCE_URL = {}
for line in (DATA / "SOURCES.md").read_text().splitlines():
    parts = [p.strip() for p in line.split("|")]
    if len(parts) > 5 and parts[1] and parts[1] not in ("source_id", "---") and parts[4].startswith("http"):
        SOURCE_URL[parts[1]] = f"{parts[2]} ({parts[3]}): {parts[4]}"


def header(ws, row, labels, stage2_cols=()):
    for i, lab in enumerate(labels, start=1):
        c = ws.cell(row=row, column=i, value=lab)
        c.font = HEAD
        c.fill = STAGE2_FILL if get_column_letter(i) in stage2_cols else HEAD_FILL
        c.alignment = Alignment(horizontal="center" if i > 1 else "left", wrap_text=True)


def section(ws, row, text, width):
    for i in range(1, width + 1):
        ws.cell(row=row, column=i).fill = SECTION
    ws.cell(row=row, column=1, value=text).font = BOLD


# ---------------------------------------------------------------- Inputs sheet
INPUT_ROWS = [
    ("Income statement (£m)", None, None),
    ("revenue", "Revenue", GBP),
    ("underlying_operating_profit", "Underlying operating profit", GBP),
    ("underlying_pbt", "Underlying profit before tax", GBP),
    ("statutory_pbt", "Statutory profit before tax", GBP),
    ("dep_ppe", "Depreciation: property, plant & equipment", GBP),
    ("dep_rou", "Depreciation: right-of-use (leased) assets", GBP),
    ("amortisation", "Amortisation of intangibles", GBP),
    ("Balance sheet at year end (£m)", None, None),
    ("intangibles", "Intangible assets", GBP),
    ("ppe", "Property, plant & equipment", GBP),
    ("right_of_use", "Right-of-use assets", GBP),
    ("pension_asset", "Defined benefit pension surplus", GBP),
    ("inventories", "Inventories", GBP),
    ("receivables", "Trade and other receivables", GBP),
    ("cash", "Cash and cash equivalents", GBP),
    ("total_current_assets", "Total current assets", GBP),
    ("total_assets", "Total assets", GBP),
    ("trade_payables", "Trade and other payables (current)", GBP),
    ("current_lease_liabilities", "Lease liabilities (current)", GBP),
    ("total_current_liabilities", "Total current liabilities", GBP),
    ("noncurrent_lease_liabilities", "Lease liabilities (non-current)", GBP),
    ("borrowings", "Borrowings (RCF)", GBP),
    ("total_equity", "Total equity", GBP),
    ("Cash flow and investment (£m)", None, None),
    ("capex", "Capital expenditure (total, per Greggs)", GBP),
    ("operating_cash_flow", "Net cash from operating activities", GBP),
    ("lease_principal_repaid", "Lease principal repaid", GBP),
    ("Operating KPIs", None, None),
    ("lfl_company_pct", "Like-for-like sales growth, company shops", PCT),
    ("shops_year_end", "Shops at year end", INT),
    ("net_openings", "Net shop openings", INT),
    ("reported_roce_pct", "ROCE as reported by Greggs", PCT),
]


def build_inputs(wb, a):
    ws = wb.create_sheet("Inputs")
    ws["A1"] = "Greggs plc: reported figures (hard-coded inputs, blue)"
    ws["A1"].font = TITLE
    ws["A2"] = "FY2025 (grey header) is Stage 2 only: published 3 Mar 2026, after the Stage 1 cut-off of 28 Feb 2026."
    ws["A2"].font = Font(name=FONT, italic=True)
    header(ws, 4, ["£m unless stated", "FY2019"] + [f"FY{y}" for y in YEARS] + ["Source"], stage2_cols=("H",))
    rows = {}
    r = 5
    for key, label, fmt_ in INPUT_ROWS:
        if label is None:
            section(ws, r, key, 9)
            r += 1
            continue
        ws.cell(row=r, column=1, value=label).font = BLACK
        for y in YEARS:
            v = a.loc[y, key]
            if pd.isna(v):
                continue
            if key.endswith("_pct"):
                v = v / 100
            c = ws[f"{YCOL[y]}{r}"]
            c.value = float(v)
            c.font = BLUE
            c.number_format = fmt_
        rows[key] = r
        r += 1
    ws[f"B{rows['revenue']}"] = 1167.9
    ws[f"B{rows['revenue']}"].font = BLUE
    ws[f"B{rows['revenue']}"].number_format = GBP
    r += 1
    ws.cell(row=r, column=1, value="FY2019 closing capital employed (Greggs ROCE reconciliation)").font = BLACK
    ws[f"B{r}"] = FY2019_CLOSING_CE
    ws[f"B{r}"].font = BLUE
    ws[f"B{r}"].number_format = GBP
    ws[f"B{r}"].comment = Comment("Opening capital employed for FY2020, from the ROCE note in the FY2021 preliminary results.", "model")
    rows["ce_2019"] = r
    r += 2
    ws.cell(row=r, column=1, value="Source documents per column").font = BOLD
    r += 1
    for y in YEARS:
        sid = a.loc[y, "source_id"]
        ws.cell(row=r, column=1, value=f"FY{y}: {sid}").font = BLACK
        ws.cell(row=r, column=2, value=SOURCE_URL.get(sid, "")).font = Font(name=FONT, size=9)
        r += 1
    ws.cell(row=r, column=1, value="Full source list and definitions: data/SOURCES.md").font = Font(name=FONT, italic=True)
    for y in YEARS:
        ws[f"I{rows['revenue']}"] = "Preliminary results of the following March"
    ws.column_dimensions["A"].width = 52
    for col in "BCDEFGH":
        ws.column_dimensions[col].width = 11
    ws.column_dimensions["I"].width = 40
    ws.freeze_panes = "B5"
    return rows


HALF_ROWS = [
    ("revenue", "Revenue", GBP),
    ("underlying_operating_profit", "Underlying operating profit", GBP),
    ("underlying_pbt", "Underlying profit before tax", GBP),
    ("total_assets", "Total assets", GBP),
    ("total_current_liabilities", "Total current liabilities", GBP),
    ("capex", "Capital expenditure", GBP),
    ("dep_ppe", "Depreciation: PP&E", GBP),
    ("dep_rou", "Depreciation: right-of-use", GBP),
    ("amortisation", "Amortisation", GBP),
    ("lfl_company_pct", "LFL growth, company shops", PCT),
    ("shops_period_end", "Shops at period end", INT),
]


def build_half(wb, h):
    ws = wb.create_sheet("HalfYear")
    ws["A1"] = "Greggs plc: first-half figures (26 weeks to late June / early July)"
    ws["A1"].font = TITLE
    header(ws, 3, ["£m unless stated"] + HALVES + ["Source"])
    rows = {}
    r = 4
    for key, label, fmt_ in HALF_ROWS:
        ws.cell(row=r, column=1, value=label).font = BLACK
        for p in HALVES:
            v = h.loc[p, key]
            if pd.isna(v):
                continue
            if key.endswith("_pct"):
                v = v / 100
            c = ws[f"{HCOL[p]}{r}"]
            c.value = float(v)
            c.font = BLUE
            c.number_format = fmt_
        rows[key] = r
        r += 1
    ws.cell(row=r, column=1, value="Capital employed (total assets - current liabilities)").font = BOLD
    for p in HALVES:
        c = ws[f"{HCOL[p]}{r}"]
        c.value = f"={HCOL[p]}{rows['total_assets']}-{HCOL[p]}{rows['total_current_liabilities']}"
        c.number_format = GBP
        c.font = BLACK
    rows["ce"] = r
    r += 2
    for p in HALVES:
        sid = h.loc[p, "source_id"]
        ws.cell(row=r, column=1, value=f"{p}: {sid}").font = BLACK
        ws.cell(row=r, column=2, value=SOURCE_URL.get(sid, "")).font = Font(name=FONT, size=9)
        r += 1
    ws.column_dimensions["A"].width = 50
    for col in "BCDEFG":
        ws.column_dimensions[col].width = 11
    return rows


# --------------------------------------------------------------- Analysis sheet
def build_analysis(wb, ir):
    ws = wb.create_sheet("Analysis")
    ws["A1"] = "Ratios and decomposition (all formulas)"
    ws["A1"].font = TITLE
    ws["A2"] = "ROCE = underlying PBT / average capital employed (Greggs' definition) = PBT margin x asset turnover"
    ws["A2"].font = Font(name=FONT, italic=True)
    header(ws, 4, ["Metric", ""] + [f"FY{y}" for y in YEARS], stage2_cols=("H",))
    I = lambda key, y: f"Inputs!{YCOL[y]}{ir[key]}"  # noqa: E731
    rows = {}
    r = 5

    def line(key, label, fn, fmt_, years=YEARS, bold=False):
        nonlocal r
        ws.cell(row=r, column=1, value=label).font = BOLD if bold else BLACK
        for y in years:
            c = ws[f"{YCOL[y]}{r}"]
            c.value = "=" + fn(y)
            c.number_format = fmt_
            c.font = GREEN if fn(y).startswith("Inputs!") and fn(y).count("!") == 1 and not any(op in fn(y) for op in "+-*/(") else BLACK
        rows[key] = r
        r += 1

    A = lambda key, y: f"{YCOL[y]}{rows[key]}"  # noqa: E731
    prev = lambda y: y - 1  # noqa: E731

    section(ws, r, "Returns", 8); r += 1
    line("ce", "Capital employed, year end (£m)", lambda y: f"{I('total_assets', y)}-{I('total_current_liabilities', y)}", GBP)
    line("avg_ce", "Average capital employed (£m)",
         lambda y: f"(Inputs!B{ir['ce_2019']}+{A('ce', y)})/2" if y == 2020 else f"({A('ce', prev(y))}+{A('ce', y)})/2", GBP)
    line("pbt", "Underlying PBT (£m)", lambda y: I("underlying_pbt", y), GBP)
    line("roce", "ROCE", lambda y: f"{A('pbt', y)}/{A('avg_ce', y)}", PCT, bold=True)
    line("roce_check", "Check: computed minus reported ROCE", lambda y: f"{A('roce', y)}-{I('reported_roce_pct', y)}", PCT2)
    line("margin", "PBT margin", lambda y: f"{A('pbt', y)}/{I('revenue', y)}", PCT2)
    line("turnover", "Asset turnover (revenue / avg capital employed)", lambda y: f"{I('revenue', y)}/{A('avg_ce', y)}", MULT)

    section(ws, r, "Where the margin goes (% of revenue)", 8); r += 1
    line("da", "D&A (£m)", lambda y: f"{I('dep_ppe', y)}+{I('dep_rou', y)}+{I('amortisation', y)}", GBP)
    line("ebitda_m", "EBITDA margin", lambda y: f"({I('underlying_operating_profit', y)}+{A('da', y)})/{I('revenue', y)}", PCT2)
    line("da_m", "D&A % revenue", lambda y: f"{A('da', y)}/{I('revenue', y)}", PCT2)
    line("fin_m", "Net finance cost % revenue",
         lambda y: f"({I('underlying_operating_profit', y)}-{I('underlying_pbt', y)})/{I('revenue', y)}", PCT2)
    line("margin_chk", "Check: EBITDA - D&A - finance - PBT margin", lambda y: f"{A('ebitda_m', y)}-{A('da_m', y)}-{A('fin_m', y)}-{A('margin', y)}", PCT2)

    section(ws, r, "Capital intensity", 8); r += 1
    line("capex_int", "Capex % revenue", lambda y: f"{I('capex', y)}/{I('revenue', y)}", PCT)
    line("capex_dep", "Capex / owned-asset depreciation (PP&E + intangibles)",
         lambda y: f"{I('capex', y)}/({I('dep_ppe', y)}+{I('amortisation', y)})", MULT)
    line("fcf", "Free cash flow after leases and capex (£m)",
         lambda y: f"{I('operating_cash_flow', y)}-{I('lease_principal_repaid', y)}-{I('capex', y)}", GBP)
    line("wc", "Trade working capital (£m)", lambda y: f"{I('inventories', y)}+{I('receivables', y)}-{I('trade_payables', y)}", GBP)
    line("wc_m", "Trade working capital % revenue", lambda y: f"{A('wc', y)}/{I('revenue', y)}", PCT)

    section(ws, r, "Where growth comes from", 8); r += 1
    line("growth", "Revenue growth", lambda y: f"{I('revenue', y)}/Inputs!{YCOL[y - 1]}{ir['revenue']}-1", PCT)
    line("lfl", "of which: company-shop like-for-like", lambda y: I("lfl_company_pct", y), PCT)
    line("non_lfl", "of which: new shops, franchise and other (residual)", lambda y: f"{A('growth', y)}-{A('lfl', y)}", PCT)
    line("rev_shop", "Revenue per shop (£k)", lambda y: f"1000*{I('revenue', y)}/{I('shops_year_end', y)}", GBP)

    # Bridges
    r += 1
    section(ws, r, "ROCE bridge: log split of the change into margin and turnover (shares add to 100%)", 8); r += 1
    header(ws, r, ["Period", "", "ROCE start", "ROCE end", "Change", "Margin effect", "Turnover effect", "Turnover share"])
    r += 1
    bridge_rows = {}
    for s, e in [(2022, 2024), (2023, 2024), (2024, 2025), (2022, 2025)]:
        ws.cell(row=r, column=1, value=f"FY{s} to FY{e}" + ("  (Stage 2)" if e == 2025 else "  (Stage 1)")).font = BLACK
        rs, re_ = A("roce", s), A("roce", e)
        ws[f"C{r}"] = f"={rs}"
        ws[f"D{r}"] = f"={re_}"
        ws[f"E{r}"] = f"=D{r}-C{r}"
        ws[f"F{r}"] = f"=E{r}*LN({A('margin', e)}/{A('margin', s)})/LN(D{r}/C{r})"
        ws[f"G{r}"] = f"=E{r}*LN({A('turnover', e)}/{A('turnover', s)})/LN(D{r}/C{r})"
        ws[f"H{r}"] = f"=G{r}/E{r}"
        for col, f in zip("CDEFGH", [PCT, PCT, PP, PP, PP, PCT]):
            ws[f"{col}{r}"].number_format = f if f != PP else '+0.0%;-0.0%;"-"'
            ws[f"{col}{r}"].font = BLACK
        bridge_rows[(s, e)] = r
        r += 1

    r += 1
    section(ws, r, "Return on the extra capital: change in PBT / change in average capital employed", 8); r += 1
    inc_rows = {}
    for s, e in [(2022, 2024), (2022, 2025), (2024, 2025)]:
        ws.cell(row=r, column=1, value=f"Incremental ROCE FY{s} to FY{e}").font = BLACK
        ws[f"C{r}"] = f"=({A('pbt', e)}-{A('pbt', s)})/({A('avg_ce', e)}-{A('avg_ce', s)})"
        ws[f"C{r}"].number_format = PCT
        inc_rows[(s, e)] = r
        r += 1

    ws.column_dimensions["A"].width = 56
    for col in "BCDEFGH":
        ws.column_dimensions[col].width = 13
    ws.freeze_panes = "C5"
    return rows, bridge_rows, inc_rows


# -------------------------------------------------------- Rolling 12 months sheet
def build_ltm(wb, ir, hr):
    ws = wb.create_sheet("Rolling12m")
    ws["A1"] = "Rolling 12-month ROCE from half-year data (about twice the data points of the annual series)"
    ws["A1"].font = TITLE
    ws["A2"] = ("LTM at H1 of year t = FY(t-1) - H1(t-1) + H1(t). Average capital employed uses the three balance sheets "
                "spanning the 12 months. Points overlap, so read them as a trend, not as independent observations.")
    ws["A2"].font = Font(name=FONT, italic=True)
    ws["A2"].alignment = Alignment(wrap_text=True)
    ws.row_dimensions[2].height = 30
    I = lambda key, y: f"Inputs!{YCOL[y]}{ir[key]}"  # noqa: E731
    H = lambda key, p: f"HalfYear!{HCOL[p]}{hr[key]}"  # noqa: E731
    ce_fy = lambda y: f"({I('total_assets', y)}-{I('total_current_liabilities', y)})"  # noqa: E731
    points = []
    for y in range(2021, 2026):
        h1 = f"H1 {y}"
        if y >= 2022:
            prev_h1 = f"H1 {y - 1}"
            points.append((f"LTM H1 {y}", {k: f"{I(k, y - 1)}-{H(k, prev_h1)}+{H(k, h1)}" for k in ["revenue", "underlying_pbt", "capex"]},
                           (H("ce", prev_h1), ce_fy(y - 1), H("ce", h1)), False))
        points.append((f"FY{y}", {k: I(k, y) for k in ["revenue", "underlying_pbt", "capex"]},
                       (ce_fy(y - 1), H("ce", h1), ce_fy(y)), y == 2025))
    labels = [p[0] for p in points]
    stage2 = tuple(get_column_letter(2 + i) for i, p in enumerate(points) if p[3])
    header(ws, 4, ["£m"] + labels, stage2_cols=stage2)
    metrics = [("Revenue", "revenue", GBP), ("Underlying PBT", "underlying_pbt", GBP), ("Capex", "capex", GBP),
               ("Capital employed: start", 0, GBP), ("Capital employed: middle", 1, GBP), ("Capital employed: end", 2, GBP)]
    for j, (lab, _, _) in enumerate(metrics):
        ws.cell(row=5 + j, column=1, value=lab).font = BLACK
    for i, (lab, vals, ces, _) in enumerate(points):
        col = get_column_letter(2 + i)
        for j, (_, key, f) in enumerate(metrics):
            c = ws[f"{col}{5 + j}"]
            c.value = "=" + (vals[key] if isinstance(key, str) else ces[key])
            c.number_format = f
            c.font = GREEN
        ws[f"{col}11"] = f"=AVERAGE({col}8:{col}10)"
        ws[f"{col}12"] = f"={col}6/{col}11"
        ws[f"{col}13"] = f"={col}6/{col}5"
        ws[f"{col}14"] = f"={col}5/{col}11"
        ws[f"{col}15"] = f"={col}7/{col}5"
        for rr, f in zip(range(11, 16), [GBP, PCT, PCT2, MULT, PCT]):
            ws[f"{col}{rr}"].number_format = f
            ws[f"{col}{rr}"].font = BLACK
    for rr, lab in zip(range(11, 16), ["Average capital employed", "ROCE (rolling 12m)", "PBT margin", "Asset turnover", "Capex % revenue"]):
        ws.cell(row=rr, column=1, value=lab).font = BOLD if rr == 12 else BLACK
    ws.column_dimensions["A"].width = 30
    for i in range(len(points)):
        ws.column_dimensions[get_column_letter(2 + i)].width = 12

    ch = LineChart()
    ch.title = "Rolling 12-month ROCE"
    ch.y_axis.number_format = "0%"
    ch.add_data(Reference(ws, min_col=1, max_col=1 + len(points), min_row=12), titles_from_data=True, from_rows=True)
    ch.set_categories(Reference(ws, min_col=2, max_col=1 + len(points), min_row=4))
    ch.height, ch.width = 7.5, 18
    _tidy_chart(ch)
    ws.add_chart(ch, "B18")
    return len(points)


def _tidy_chart(ch):
    ch.roundedCorners = False
    if ch.legend is not None:
        ch.legend.overlay = False
    if ch.title is not None:
        ch.title.overlay = False
    ch.x_axis.delete = False
    ch.y_axis.delete = False


# --------------------------------------------------------------- Forecast sheet
def build_forecast(wb, ir, hr):
    ws = wb.create_sheet("Stage1_Forecast")
    ws["A1"] = "Stage 1: FY2025 ROCE forecast using only information published by 28 Feb 2026"
    ws["A1"].font = TITLE
    ws["A2"] = "Yellow cells are assumptions: change them and every scenario recalculates."
    ws["A2"].font = Font(name=FONT, italic=True)
    I = lambda key, y: f"Inputs!{YCOL[y]}{ir[key]}"  # noqa: E731
    H = lambda key, p: f"HalfYear!{HCOL[p]}{hr[key]}"  # noqa: E731

    def put(row, label, value, fmt_, font=BLACK, fill=None, note=None):
        ws.cell(row=row, column=1, value=label).font = BLACK
        c = ws[f"B{row}"]
        c.value = value
        c.number_format = fmt_
        c.font = font
        if fill:
            c.fill = fill
        if note:
            ws[f"C{row}"] = note
            ws[f"C{row}"].font = Font(name=FONT, size=9, italic=True)

    section(ws, 4, "Assumptions", 3)
    put(5, "FY2025 revenue (£m)", 2151.0, GBP, BLUE, YELLOW, "Q4 trading update, 8 Jan 2026: total sales £2,151m (+6.8%)")
    put(6, "FY2025 capex guidance (£m)", 300.0, GBP, BLUE, YELLOW, "Interim results, 29 Jul 2025: 'circa £300m'")
    put(7, "H2 owned-asset depreciation vs H1 run-rate", 1.05, "0.00x", BLUE, YELLOW, "Assumption: new assets keep lifting depreciation")
    section(ws, 9, "Capital employed build", 3)
    put(10, "Capital employed FY2024 (£m)", f"={I('total_assets', 2024)}-{I('total_current_liabilities', 2024)}", GBP, GREEN)
    put(11, "Capital employed H1 2025 (£m)", f"={H('ce', 'H1 2025')}", GBP, GREEN)
    put(12, "H2 2025 capex (£m)", f"=B6-{H('capex', 'H1 2025')}", GBP)
    put(13, "H2 2025 owned-asset depreciation (£m)", f"=({H('dep_ppe', 'H1 2025')}+{H('amortisation', 'H1 2025')})*B7", GBP)
    put(14, "Forecast capital employed FY2025 (£m)", "=B11+B12-B13", GBP, BOLD,
        note="Simplification: leases, working capital and net cash held at June 2025 levels")
    put(15, "Forecast average capital employed (£m)", "=(B10+B14)/2", GBP)
    put(16, "H2 2024 underlying PBT (£m)", f"={I('underlying_pbt', 2024)}-{H('underlying_pbt', 'H1 2024')}", GBP)
    put(17, "H1 2025 underlying PBT (£m, actual)", f"={H('underlying_pbt', 'H1 2025')}", GBP, GREEN)

    section(ws, 19, "Scenarios", 6)
    header(ws, 20, ["Scenario", "H2 PBT vs H2 2024", "FY2025 PBT (£m)", "ROCE", "PBT margin", "Asset turnover"])
    for i, (name, g) in enumerate([("Bear", -0.10), ("Central", -0.05), ("Bull", 0.0)]):
        r = 21 + i
        ws[f"A{r}"] = name
        ws[f"A{r}"].font = BOLD if name == "Central" else BLACK
        ws[f"B{r}"] = g
        ws[f"B{r}"].font = BLUE
        ws[f"B{r}"].fill = YELLOW
        ws[f"C{r}"] = f"=$B$17+$B$16*(1+B{r})"
        ws[f"D{r}"] = f"=C{r}/$B$15"
        ws[f"E{r}"] = f"=C{r}/$B$5"
        ws[f"F{r}"] = "=$B$5/$B$15"
        for col, f in zip("BCDEF", [PCT, GBP, PCT, PCT2, MULT]):
            ws[f"{col}{r}"].number_format = f
    section(ws, 25, "Prediction written down before the FY2025 results", 6)
    preds = [
        "P1  ROCE falls below FY2024's 20.3% (central 16.3%, range 15.7% to 16.8%)",
        "P2  Asset turnover falls (capital grows faster than sales)",
        "P3  PBT margin does not improve",
        "P4  Capex stays above 10% of revenue and above 2x owned-asset depreciation",
        "P5  Lower asset turnover explains more than half of the ROCE fall",
    ]
    for i, p in enumerate(preds):
        ws[f"A{26 + i}"] = p
        ws[f"A{26 + i}"].font = BLACK
    ws.column_dimensions["A"].width = 44
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 18
    for col in "DEF":
        ws.column_dimensions[col].width = 14


# -------------------------------------------------------------- Scorecard sheet
def build_scorecard(wb, ar, br):
    ws = wb.create_sheet("Stage2_Scorecard")
    ws["A1"] = "Stage 2: Stage 1 prediction vs FY2025 actuals (published 3 Mar 2026)"
    ws["A1"].font = TITLE
    header(ws, 3, ["Prediction", "Predicted", "Actual FY2025", "FY2024", "Result"])
    A = lambda key, y: f"Analysis!{YCOL[y]}{ar[key]}"  # noqa: E731
    rows = [
        ("P1 ROCE falls", "=Stage1_Forecast!D22", f"={A('roce', 2025)}", f"={A('roce', 2024)}", "=IF(C4<D4,\"Correct\",\"Wrong\")", PCT),
        ("P2 Asset turnover falls", "=Stage1_Forecast!F22", f"={A('turnover', 2025)}", f"={A('turnover', 2024)}", "=IF(C5<D5,\"Correct\",\"Wrong\")", MULT),
        ("P3 No margin improvement", "=Stage1_Forecast!E22", f"={A('margin', 2025)}", f"={A('margin', 2024)}", "=IF(C6<=D6,\"Correct\",\"Wrong\")", PCT2),
        ("P4 Capex > 10% of revenue", 0.10, f"={A('capex_int', 2025)}", f"={A('capex_int', 2024)}", "=IF(C7>B7,\"Correct\",\"Wrong\")", PCT),
        ("P5 Turnover share of ROCE fall > 50%", 0.5, f"=Analysis!H{br[(2024, 2025)]}", "", "=IF(C8>B8,\"Correct\",\"Wrong\")", PCT),
    ]
    for i, (lab, p, act, prev, res, f) in enumerate(rows):
        r = 4 + i
        ws[f"A{r}"] = lab
        for col, v in zip("BCDE", [p, act, prev, res]):
            ws[f"{col}{r}"] = v
            ws[f"{col}{r}"].font = BLUE if isinstance(v, float) else (GREEN if str(v).startswith("=Analysis") or str(v).startswith("=Stage1") else BLACK)
            if col != "E":
                ws[f"{col}{r}"].number_format = f
    ws["A10"] = "Full split of the FY2025 ROCE fall (pp)"
    ws["A10"].font = BOLD
    b = br[(2024, 2025)]
    lines = [
        ("Asset turnover (more capital per £ of sales)", f"=Analysis!G{b}"),
        ("Depreciation of the new assets", f"=Analysis!F{b}*(-({A('da_m', 2025)}-{A('da_m', 2024)}))/({A('margin', 2025)}-{A('margin', 2024)})"),
        ("Finance cost (leases, RCF, lost interest on cash)", f"=Analysis!F{b}*(-({A('fin_m', 2025)}-{A('fin_m', 2024)}))/({A('margin', 2025)}-{A('margin', 2024)})"),
        ("Operating squeeze (EBITDA margin: wages, food, volumes)", f"=Analysis!F{b}*({A('ebitda_m', 2025)}-{A('ebitda_m', 2024)})/({A('margin', 2025)}-{A('margin', 2024)})"),
        ("Total change in ROCE", "=SUM(B11:B14)"),
        ("Share linked to the capital programme (first three lines)", "=SUM(B11:B13)/B15"),
    ]
    for i, (lab, f) in enumerate(lines):
        r = 11 + i
        ws[f"A{r}"] = lab
        ws[f"B{r}"] = f
        ws[f"B{r}"].number_format = '+0.0%;-0.0%;"-"' if i < 5 else PCT
        ws[f"A{r}"].font = BOLD if i >= 4 else BLACK
    ws["A18"] = "Check: total equals reported ROCE change"
    ws["B18"] = f"=B15-({A('roce', 2025)}-{A('roce', 2024)})"
    ws["B18"].number_format = PCT2

    bar = BarChart()
    bar.type = "bar"
    bar.title = "FY2025 ROCE fall by cause"
    bar.add_data(Reference(ws, min_col=2, min_row=11, max_row=14))
    bar.set_categories(Reference(ws, min_col=1, min_row=11, max_row=14))
    bar.legend = None
    bar.y_axis.number_format = "0.0%"
    bar.x_axis.tickLblPos = "low"  # keep category labels clear of the negative bars
    bar.series[0].invertIfNegative = False  # otherwise Excel draws the negative bars white
    bar.series[0].graphicalProperties.solidFill = "7F7F7F"
    bar.series[0].graphicalProperties.line.solidFill = "7F7F7F"
    bar.height, bar.width = 7, 16
    _tidy_chart(bar)
    ws.add_chart(bar, "D10")
    ws.column_dimensions["A"].width = 58
    for col in "BCDE":
        ws.column_dimensions[col].width = 15


def build_readme(wb):
    ws = wb.active
    ws.title = "README"
    text = [
        ("Greggs plc: was growth bought with capital rather than earned through margin?", TITLE),
        ("Independent analysis. Original project Jan-Feb 2026; rebuilt from scratch Dec 2026 using Greggs' published results.", BLACK),
        ("", BLACK),
        ("How the workbook is organised", BOLD),
        ("Inputs: reported figures FY2020-FY2025 (blue = typed from Greggs filings, source per column)", BLACK),
        ("HalfYear: first-half figures H1 2021-H1 2025", BLACK),
        ("Analysis: ROCE, margin x turnover split, capex intensity, growth split, bridges (all formulas)", BLACK),
        ("Rolling12m: rolling 12-month ROCE at every half-year, for more data points than the annual series", BLACK),
        ("Stage1_Forecast: the FY2025 forecast made only with data published by 28 Feb 2026 (yellow = assumptions)", BLACK),
        ("Stage2_Scorecard: the forecast scored against the FY2025 results (published 3 Mar 2026)", BLACK),
        ("", BLACK),
        ("Colour code", BOLD),
        ("Blue text: hard-coded input from a filing  |  Black: formula  |  Green: link to another sheet  |  Yellow fill: assumption you can change  |  Grey header: Stage 2 (post cut-off) data", BLACK),
        ("", BLACK),
        ("Checks built in: Analysis 'computed minus reported ROCE' row should be ~0 for FY2021-FY2025; margin check row should be 0; Stage2 B18 should be 0.", BLACK),
        ("The same numbers are produced independently by the Python scripts in analysis/ (see README.md in the repository).", BLACK),
    ]
    for i, (t, f) in enumerate(text, start=1):
        ws.cell(row=i, column=1, value=t).font = f
    ws.column_dimensions["A"].width = 140


def main():
    a = pd.read_csv(DATA / "greggs_annual.csv").set_index("fiscal_year")
    h = pd.read_csv(DATA / "greggs_halfyear.csv").set_index("period")
    wb = Workbook()
    build_readme(wb)
    ir = build_inputs(wb, a)
    hr = build_half(wb, h)
    ar, br, _ = build_analysis(wb, ir)
    build_ltm(wb, ir, hr)
    build_forecast(wb, ir, hr)
    build_scorecard(wb, ar, br)
    out = ROOT / "model" / "greggs_model.xlsx"
    wb.save(out)
    print(f"saved {out}")



if __name__ == "__main__":
    main()
