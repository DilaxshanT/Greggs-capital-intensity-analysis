# Greggs plc: was growth bought with capital rather than earned through margin?

*Project summary. Original analysis Jan–Feb 2026; rebuilt from scratch in December 2026 from Greggs' published results. Full repository: <https://github.com/DilaxshanT/Greggs-capital-intensity-analysis>*

## The question

Greggs grew revenue from £1.23bn (FY2021) to £2.15bn (FY2025) and opened about 560 net new shops. Over the same period, underlying return on capital employed (ROCE) fell from 23.0% to 16.0%. **Hypothesis:** that growth was funded mainly by capital-intensive expansion (new shops and supply-chain capacity) rather than by margin improvement, so returns would fall as the new capital reached the balance sheet.

## The answer in one line

**Largely right, but for a subtler reason than the simple version claims.** About 78% of the FY2025 ROCE fall (20.3% to 16.0%) is linked to the capital programme. The rest is cost inflation outrunning weak like-for-like sales.

## How it was tested

| | Stage 1: ex-ante | Stage 2: ex-post |
| --- | --- | --- |
| Data | Only documents published by 28 Feb 2026 (FY2020–24 results, H1 2021–H1 2025 interims, Jan 2026 trading update). The cut-off is enforced in code | Adds the FY2025 results (3 Mar 2026) |
| Output | Five testable predictions and a FY2025 ROCE forecast | Each prediction scored right or wrong |

- **Method:** exact accounting identities (ROCE = PBT margin × asset turnover; PBT margin = EBITDA margin − D&A − finance costs) and a rolling 12-month ROCE series built from half-year data. There are no regressions, because five annual data points can't support one.
- **Data check:** the model reproduces Greggs' own reported ROCE to within 0.1pp for every year from FY2021 to FY2025.
- **Tools:** Python (pandas, matplotlib) and an Excel model with 301 live formulas. The two produce identical numbers.

## Scorecard

| Prediction (made with data to 28 Feb 2026) | Predicted | Actual | Result |
| --- | --- | --- | --- |
| ROCE falls below FY2024's 20.3% | 16.3% (15.7–16.8%) | 16.0% | Correct |
| Asset turnover falls | 2.02x | 2.01x | Correct |
| PBT margin does not improve | 8.1% | 8.0% | Correct |
| Capex above 10% of revenue and 2x owned depreciation | >10%, >2x | 13.4%, 3.0x | Correct |
| Lower turnover explains more than half the fall | >50% | 31% | **Wrong** |

## What drove the fall

![FY2025 ROCE bridge](../outputs/charts/stage2_roce_bridge.png)

| FY2025 ROCE fall (−4.3pp) | pp | Capital-linked? |
| --- | --- | --- |
| Lower asset turnover | −1.3 | Yes |
| Depreciation of new assets | −1.1 | Yes |
| Finance costs (leases, credit facility, less interest on cash) | −0.9 | Yes |
| Operating squeeze (EBITDA margin) | −1.0 | No |

## Key findings

1. **Capital intensity nearly tripled.** Capex went from 4.7% of revenue in FY2021 to 13.4% in FY2025, about 3x the depreciation on owned assets.
2. **The new capital has earned little so far.** An extra £367m of average capital employed since FY2022 added only £24m of profit, an **incremental ROCE of 6.4%** against about 21% on the existing business.
3. **Growth is increasingly bought.** Like-for-like growth slowed from 17.8% to 2.4%. By 2025, about two-thirds of revenue growth came from new shops and other channels.
4. **Cash conversion collapsed.** Free cash flow after leases and capex fell from £179m (FY2021) to −£14m (FY2025). Net cash went from £195m (FY2023) to £46m.
5. **Where I was wrong.** The simple margin × turnover split puts 69% of the fall on margin. The hypothesis only holds once depreciation and financing costs are recognised as the P&L cost of the new capital. Over FY2022–FY2025 as a whole, operating-cost inflation is the largest single drag.

## Limitations and what to watch

- Greggs doesn't split like-for-like growth into price and volume, so weak volumes are inferred, not measured.
- Much of the capex is supply-chain capacity that is not yet fully used. Greggs guides capex down to about £200m in 2026. **If ROCE recovers in FY2026–27 as capex falls, this was an investment-cycle dip, not structural decline.** That is the next test.
- An obvious extension is a peer comparison with other UK food-to-go and restaurant chains.

*Not investment advice. Code written with AI assistance; analysis choices and conclusions are the author's own.*
