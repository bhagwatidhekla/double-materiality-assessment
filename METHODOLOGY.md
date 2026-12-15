# Methodology

## 1. Scope

Atul Ltd, standalone, FY2025-26. Sources: Annual Report 2025-26 (management discussion and analysis, financial statements) and the BRSR for FY2025-26. Page numbers are printed pages and sit next to every number in `data/`.

## 2. Long list and top-down screen

The long list is the 26 sub-topics of the ten ESRS topical standards (Delegated Regulation (EU) 2023/2772, Appendix A of ESRS 1). The revised ESRS 1 (Delegated Regulation (EU) 2026/1563) makes this list non-binding and lets a company conclude at topic level where the answer is evident from its strategy, business model, sector or geography. I used that for 8 sub-topics and wrote the reason for each in `data/topic_longlist.csv`. The rest go to IRO level.

## 3. Impact materiality

Each impact is scored 1 to 5 on scale, scope and irremediable character (negative impacts) or scale and scope (positive impacts). Severity is the simple average (assumption A1). Potential impacts also get a likelihood score (assumption A2).

| Case | Material when (Base) |
|---|---|
| Actual negative | severity 3.0 or more |
| Potential negative | severity 4.0 or more, or severity 3.0 or more with likelihood 3 or more |
| Potential negative, human rights | severity 3.0 or more with likelihood 2 or more (severity takes precedence) |
| Actual positive | scale and scope average 3.0 or more |
| Potential positive | as above, with likelihood 3 or more |

No impact is netted against mitigation that is not yet in place.

## 4. Financial materiality

Each risk and opportunity is sized in Rs crore from a public base figure and one assumed factor (Fin_Drivers sheet, assumptions A3 to A14), then banded: under 10, 10 to 30, 30 to 100, 100 to 300, over 300 (assumption A15). Band 5 is material at any likelihood, band 4 with likelihood 2 or more, band 3 with likelihood 3 or more. Time horizons follow ESRS 1: short term is the reporting period, medium term up to five years, long term beyond five years.

## 5. Roll-up

A sub-topic is material if any of its IROs is material or if the top-down screen found it evidently material. A topic is material if any sub-topic is. The result is labelled Both, Impact only, Financial only or Not material.

## 6. Scenarios

Strict and Lenient move every threshold by half a severity point or one likelihood step (Rules sheet). Results: Strict 4, Base 8, Lenient 10 material topics.

## 7. Comparison with the BRSR

Atul's BRSR (Section A question 26) lists eight material issues. Each is mapped to ESRS topics in `data/atul_brsr_material_issues.csv`. Customer relations and innovation have no ESRS sustainability topic and are left unmapped.

## 8. Chart scores

The matrix plots the highest impact score (severity) and highest financial score (average of band and likelihood) in each topic. An item that fails its test is capped at 2.75 so it sits below the 3.0 line. These scores are only for the chart; materiality comes from the rules above.

## 9. Assumptions

- **A1** Severity is the simple average of its criteria: mean
- **A2** Scales run 1 (low) to 5 (very high); likelihood 1 = under 10%, 2 = 10-33%, 3 = 33-66%, 4 = 66-90%, 5 = over 90%: 1 to 5
- **A3** Illustrative carbon price on Scope 1: 1000 Rs per tCO2e
- **A4** Weather-driven fall in retail crop protection sales in a bad season: 20 %
- **A5** Site outage from a physical hazard: 2 weeks at one of three main sites
- **A6** Life Science Chemicals revenue at risk from product bans over the medium term: 10 %
- **A7** Water supply cut: 1 week across operations
- **A8** Regulator closure of a dyes plant: 1 month of Colors sales
- **A9** Cost of losing key technical staff: 15 Rs cr
- **A10** Outage after a major process safety incident: 3 months at one of three main sites
- **A11** Export sales at risk from customer climate requirements: 10 %
- **A12** Medium-term growth in Performance Materials from wind and lightweighting: 15 %
- **A13** Annual savings from waste valorisation: 15 Rs cr
- **A14** Annual sales from bio-stimulants and biologicals: 20 Rs cr
- **A15** Financial magnitude bands, Rs cr: 1 under 10; 2 10-30; 3 30-100; 4 100-300; 5 over 300: 10/30/100/300 Rs cr
- **A16** Revenue from operations FY2025-26 used for scaling: 5563.57 Rs cr

## 10. Checks

The Excel model recomputes every severity, band, flag and roll-up with live formulas. The Checks sheet compares 255 values with `dma.py`; all pass.
