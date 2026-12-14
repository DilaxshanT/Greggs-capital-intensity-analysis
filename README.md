# Greggs plc: was growth bought with capital rather than earned through margin?

**Two-page summary:** [`summary/SUMMARY.md`](summary/SUMMARY.md) ([PDF](summary/Greggs_Project_Summary.pdf))

An independent financial analysis of Greggs plc (LSE: GRG), the UK food-to-go chain, built in Python and Excel from Greggs' own published results.

> **Hypothesis.** Greggs' growth since 2022 has been funded mainly by capital-intensive expansion (new shops and supply-chain capacity) rather than by margin improvement, so returns on capital will fall as the new capital lands on the balance sheet.

**Verdict: largely supported, but not for the reason the simplest version of the hypothesis gives.** Underlying ROCE fell from 20.3% to 16.0% in FY2025. About 78% of that 4.3-point fall is linked to the capital programme: lower asset turnover, plus the depreciation and finance costs the new assets bring into the P&L. The other 22% is an operating squeeze: cost inflation running ahead of like-for-like sales. Over the longer FY2022–FY2025 window, though, the squeeze on operating margin is the biggest single drag, so "capital, not margin" is too clean a story.

## Why there are two stages

The original project ran in January–February 2026, before Greggs published its FY2025 results on 3 March 2026. This repository is a **from-scratch rebuild made in December 2026**. Commit dates are real. To keep the test honest, the analysis is split in two:

| Stage | Script | Data allowed | Output |
| --- | --- | --- | --- |
| **1. Ex-ante** | `analysis/stage1_ex_ante.py` | Only documents published by **28 Feb 2026**: FY2020–FY2024 results, H1 2021–H1 2025 interims, the Jan 2026 trading update | `outputs/stage1_prediction.json`: five testable predictions and a FY2025 ROCE forecast |
| **2. Ex-post** | `analysis/stage2_ex_post.py` | Adds the FY2025 results | `outputs/stage2_scorecard.json`: each prediction marked right or wrong |

The cut-off is enforced in code (`STAGE1_CUTOFF` in `analysis/greggs.py` filters every dataset by publication date, and Stage 1 asserts that FY2025 is absent). It is not done by hand.

## Results

### Stage 1 forecast vs outcome

![Forecast vs outcome](outputs/charts/stage2_forecast_vs_actual.png)

| Prediction (made with data to 28 Feb 2026) | Predicted | Actual FY2025 | Result |
| --- | --- | --- | --- |
| P1. ROCE falls below FY2024's 20.3% | 16.3% (range 15.7–16.8%) | 16.0% | ✅ Correct, inside range |
| P2. Asset turnover falls | 2.02x | 2.01x (FY2024 2.16x) | ✅ Correct |
| P3. PBT margin does not improve | 8.06% | 7.99% (FY2024 9.42%) | ✅ Correct |
| P4. Capex above 10% of revenue and above 2x owned-asset depreciation | >10%, >2x | 13.4%, 3.0x | ✅ Correct |
| P5. Lower asset turnover explains more than half of the ROCE fall | >50% | 31% | ❌ **Wrong** |

P5 is the honest miss. The Stage 1 model's own forecast already implied a margin-led fall, so the warning sign was visible before the results came out.

### What actually drove the FY2025 fall

![ROCE bridge](outputs/charts/stage2_roce_bridge.png)

ROCE = PBT margin × asset turnover. A log split of the 4.3pp fall gives **margin −3.0pp, turnover −1.3pp**. The margin effect then splits again, because PBT margin = EBITDA margin − D&A − finance costs:

| Driver of the FY2025 ROCE fall | pp | Linked to the capital programme? |
| --- | --- | --- |
| Lower asset turnover (more capital per £ of sales) | −1.3 | Yes |
| Depreciation of the new assets (D&A rose from 6.9% to 7.5% of revenue) | −1.1 | Yes |
| Finance costs (lease interest, RCF drawn, less interest on cash spent on capex) | −0.9 | Yes |
| Operating squeeze (EBITDA margin 16.7% to 16.2%) | −1.0 | No |
| **Total** | **−4.3** | **78% capital-linked** |

### Evidence for the hypothesis

- **Capital intensity doubled.** Capex rose from 4.7% of revenue (FY2021) to 13.4% (FY2025), about 3x the depreciation of owned assets. That is investment for growth, well beyond maintenance.
- **The extra capital earned little so far.** Average capital employed rose £367m between FY2022 and FY2025, but underlying PBT rose only £24m: an **incremental ROCE of 6.4%**, against about 21% on the existing base. On data to H1 2025 it was already 12%, down from 18% for FY2022–FY2024.
- **Growth is increasingly bought, not earned.** Company-shop like-for-like growth slowed from 17.8% (2022) to 2.4% (2025). By 2025 about two-thirds of revenue growth (4.4 of 6.8pp) came from outside like-for-like: new shops, franchise and other channels.
- **Cash conversion collapsed.** Free cash flow after leases and capex went from £179m (FY2021) to £5m (FY2024) and −£14m (FY2025). Net cash fell from £195m to £46m, and Greggs ended FY2025 with £25m drawn on its revolving credit facility (nil a year earlier).

### Evidence against, or complicating it

- **Over FY2022–FY2025, margin did most of the damage.** On that longer window, 75% of the 5.0pp ROCE fall is margin. Most of that is EBITDA margin (−1.7pp of revenue), driven by cost inflation (Greggs guided to about 6% for 2025, with labour the largest cost), not depreciation.
- **Asset turnover didn't fall until FY2024.** It actually rose from 2.14x to 2.28x in FY2023, as sales grew faster than capital.
- **Volumes, not just capital.** Like-for-like growth of 2.4% against cost inflation of about 6% implies flat-to-falling transaction volumes. Greggs doesn't disclose the price and volume split, so this is inferred, not measured. Market-wide food-to-go visits fell 3.1% in 2025 (Greggs FY2025 results).
- **Timing.** Much of the capex is supply-chain capacity (new distribution and manufacturing sites) that is not yet fully earning. Greggs guides capex down to about £200m in 2026. If ROCE recovers as that capacity fills, the story becomes "temporary drag from an investment cycle" rather than "structurally lower returns". FY2026 results are the next test.

## Method notes, and what I deliberately did not do

- **No regressions.** There are five clean annual observations (FY2021–FY2025; FY2020 is Covid-distorted). Any regression on n=5 is meaningless. The analysis uses accounting identities, which hold exactly, plus a rolling 12-month series built from half-year results. That series has nine points, but they overlap, so it shows trend and timing, not statistical significance.
- **ROCE definition.** Greggs' own: underlying PBT ÷ average (total assets − current liabilities). The model reproduces Greggs' reported ROCE to within 0.1pp for every year from FY2021 to FY2025 (`analysis/checks.py`). This measure uses profit *after* interest, and capital employed includes lease assets and cash. That is why finance costs show up in the bridge.
- **Stage 1 forecast simplification.** FY2025 capital employed = June 2025 capital employed + H2 capex (from guidance) − H2 depreciation, with leases, working capital and net cash held flat. It came out at £1,125m vs £1,136m actual.
- **Peer comparison** (Greggs vs other UK food-to-go and restaurant chains) is the obvious extension and isn't done here.

## Repository layout

```
data/            Reported figures (CSV) and SOURCES.md, with a link to every document
analysis/        greggs.py (shared functions), checks.py, stage1_ex_ante.py, stage2_ex_post.py, build_excel.py
model/           greggs_model.xlsx: the same analysis in Excel, with live formulas
outputs/         Charts, tables, the Stage 1 prediction and the Stage 2 scorecard
summary/         Two-page project summary (Markdown and PDF)
```

### Run it

```bash
pip install -r requirements.txt
python analysis/checks.py          # data integrity: balance sheets, ROCE reproduction
python analysis/stage1_ex_ante.py  # writes the prediction (data to 28 Feb 2026 only)
python analysis/stage2_ex_post.py  # scores it against FY2025
python analysis/build_excel.py     # rebuilds model/greggs_model.xlsx from data/
```

### The Excel model

`model/greggs_model.xlsx` has these tabs: Inputs, HalfYear, Analysis, Rolling12m, Stage1_Forecast and Stage2_Scorecard. Colour code: blue = typed from a filing, black = formula, green = link to another sheet, yellow = an assumption you can change, grey header = post-cut-off (Stage 2) data. Change the H2 profit scenarios or capex guidance in Stage1_Forecast and the forecast and scorecard update. Built-in checks: computed minus reported ROCE ≈ 0, the margin identity = 0, and the bridge total = the reported change.

## Sources

Greggs plc preliminary and interim results announcements, 2022–2026. Every document, its publication date and its link are listed in [`data/SOURCES.md`](data/SOURCES.md). Figures in £m.

---

*Independent student project by Thushianthan Dilaxshan (UCL Economics), not affiliated with Greggs plc, and not investment advice. Code written with AI assistance. The analysis choices, hypothesis and conclusions are my own.*
