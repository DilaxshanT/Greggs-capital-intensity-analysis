# Sources

All figures are £m unless stated, taken from Greggs plc regulatory announcements (preliminary and interim results, trading updates). Each row in the CSVs carries a `source_id` that maps to the documents below. `source_published` is the date of the document the figure was read from, which is what the Stage 1 cut-off filters on.

| source_id | Document | Published | Link |
| --- | --- | --- | --- |
| FY21P | Preliminary results, 52 weeks ended 1 Jan 2022 (FY2021, with FY2020 comparatives) | 8 Mar 2022 | https://s204.q4cdn.com/833746791/files/doc_news/2022/03/Greggs_15356014.pdf |
| H122 | Interim results, 26 weeks ended 2 Jul 2022 (with H1 2021 comparatives) | 2 Aug 2022 | https://s204.q4cdn.com/833746791/files/doc_news/2022/08/Greggs_15507625.pdf |
| FY22P | Preliminary results, 52 weeks ended 31 Dec 2022 | 7 Mar 2023 | https://s204.q4cdn.com/833746791/files/doc_news/2023/03/Greggs_15711562.pdf |
| H123 | Interim results, 26 weeks ended 1 Jul 2023 | 1 Aug 2023 | https://s204.q4cdn.com/833746791/files/doc_news/2023/08/Greggs_15839378.pdf |
| FY23P | Preliminary results, 52 weeks ended 30 Dec 2023 | 5 Mar 2024 | https://assets.greggs.com/f/162306/x/0688f7efdb/greggs-2023-preliminary-results.pdf |
| H124 | Interim results, 26 weeks ended 29 Jun 2024 | 30 Jul 2024 | https://s204.q4cdn.com/833746791/files/doc_news/Greggs-PLC---Interim-Results-2024.pdf |
| FY24P | Preliminary results, 52 weeks ended 28 Dec 2024 | 4 Mar 2025 | https://a.storyblok.com/f/162306/x/fa0ccf33b0/preliminary-results-for-the-52-weeks-ended-28-december-2024.pdf |
| H125 | Interim results, 26 weeks ended 28 Jun 2025 | 29 Jul 2025 | https://a.storyblok.com/f/162306/x/0eb23dedb7/250728-greggs-interim-results-2025-final.pdf |
| Q425 | Q4 2025 trading update | 8 Jan 2026 | https://www.investegate.co.uk/announcement/rns/greggs--grg/q4-trading-update/9340033 |
| FY25P | Preliminary results, 52 weeks ended 27 Dec 2025 (**Stage 2 only**) | 3 Mar 2026 | https://assets.greggs.com/f/162306/x/e616871d6c/260303-greggs-2025-preliminary-results-final.pdf |

## Definitions used

- **ROCE (Greggs' own definition):** profit before tax ÷ average of opening and closing (total assets − current liabilities). The headline uses underlying (pre-exceptional) PBT. Reproducing Greggs' reported ROCE from these inputs is the first data check (`analysis/checks.py`).
- **Capital employed (CE):** total assets − total current liabilities. It includes right-of-use (lease) assets and cash.
- **Underlying** figures exclude exceptional items: FY2020 £0.8m charge, FY2023 £20.6m gain, FY2024 £14.1m gain (Twickenham bakery sale), FY2025 £4.5m charge (prior-year VAT).
- **Capex** is the total capital expenditure figure Greggs quotes in its narrative (includes intangibles).
- **LFL** is company-managed shop like-for-like cash sales growth as Greggs defines it.

## Data caveats

- FY2020 ran 53 weeks and was hit by lockdowns. It is shown but excluded from trend conclusions.
- FY2024 operating cash flow is as first published (£310.9m); Greggs restated it to £318.6m in the FY2025 results. Stage 1 uses the original.
- Greggs does not disclose a price vs transaction-volume split of LFL growth, so volume effects are inferred, not measured.
- Half-year balance sheets for H1 2022 and H1 2023 contain small items not itemised here; only total assets and current liabilities are used from them.
- Figures were transcribed from the documents above and checked by three identities: balance sheet totals, capital employed reconciliations, and reproduction of Greggs' reported ROCE to 0.1pp (FY2021–FY2025).
