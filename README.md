# Double materiality assessment

A double materiality assessment (DMA) under the revised ESRS, run end to end on public data. It takes a company from the full ESRS topic list to a list of material impacts, risks and opportunities, with every score, threshold and judgement visible.

The worked example is **Atul Ltd, FY2025-26**, a listed Indian chemicals company, using its annual report and BRSR. Atul does not report under ESRS. This is an independent learning project, not prepared with or for Atul Ltd.

![Double materiality matrix](outputs/fig1_matrix.png)

## Headline results

| ESRS topic | Result | Material sub-topics |
|---|---|---|
| E1 Climate change | Both | 3 of 3 |
| E2 Pollution | Both | 2 of 5 |
| E3 Water and marine resources | Not material | 0 of 2 |
| E4 Biodiversity and ecosystems | Impact only | 1 of 1 |
| E5 Resource use and circular economy | Impact only | 1 of 2 |
| S1 Own workforce | Both | 2 of 4 |
| S2 Workers in the value chain | Impact only | 1 of 1 |
| S3 Affected communities | Impact only | 1 of 2 |
| S4 Consumers and end-users | Impact only | 1 of 2 |
| G1 Business conduct | Not material | 0 of 4 |

- 35 IROs scored; 18 material (11 impacts, 7 risks and opportunities).
- 8 of 26 sub-topics concluded top-down, as the revised ESRS 1 allows.
- Against Atul's own BRSR material issues: E4, S3 and S4 are material only in this DMA; E3 only in the BRSR.
- From 4 to 10 material topics across the Strict and Lenient threshold scenarios.

The full list, with what would change each answer, is in [outputs/findings.md](outputs/findings.md).

## What's inside

| Path | What it is |
|---|---|
| `model/Atul_DMA_model.xlsx` | Excel model: facts, assumptions, rules for three scenarios, financial drivers, topic long list, IRO register, IRO, sub-topic and topic calculations, BRSR comparison, scenarios, data issues and 255 checks against Python (all pass) |
| `dma.py`, `charts.py` | Python engine and charts that give the same numbers |
| `atul_dma.ipynb` | Notebook that runs the assessment step by step |
| `data/` | Topic long list, IRO register, BRSR material issues, company facts with page numbers, assumptions |
| `drl/DMA_Document_Request_List.xlsx` | 33 document requests with unique IDs, grouped by step, with a progress tracker |
| `report/Atul_DMA_living_draft_ESRS2.docx` and `.pdf` | ESRS 2 IRO-1 and SBM-3 drafted point by point, with the evidence still needed |
| `report/Atul_DMA_Methodology_Report.docx` and `.pdf` | Methodology report |
| `report/Atul_DMA_Deck.pptx` and `.pdf` | 13-slide summary deck |
| `outputs/` | Result tables (CSV), five charts and findings |
| `METHODOLOGY.md` | Every rule and number explained |

## How to run

```
pip install -r requirements.txt
python dma.py        # writes outputs/*.csv and prints the result
python charts.py     # writes outputs/fig*.png
jupyter notebook atul_dma.ipynb
```

In the workbook, blue cells are inputs. Change a score, a threshold or an assumption and every result updates. The Checks sheet compares the workbook with the Python engine.

## Standards

- ESMA, Fact-finding on materiality disclosures in sustainability statements (ESMA32-846262651-5288), October 2025: Benchmark for how the assessment is disclosed
- ESRS 1 General requirements, chapter 3 Double materiality, as revised by Commission Delegated Regulation (EU) 2026/1563 (adopted 3 July 2026, OJ 21 September 2026, in force 10 November 2026, applies to financial years from 1 January 2027): Impact and financial materiality criteria, top-down conclusions, no netting, time horizons.
- ESRS 2 General disclosures (revised 2026), IRO-1 and SBM-3 (paragraphs 27 to 31): What the process disclosure and the list of material IROs must say.
- Commission Delegated Regulation (EU) 2023/2772 of 31 July 2023 (first set of ESRS): Topic and sub-topic list used as the long list (now non-binding).
- EFRAG IG 1 Materiality Assessment Implementation Guidance, May 2024: Steps, scoring scales, evidence and documentation.
- Directive (EU) 2022/2464 (CSRD), as amended by the Omnibus I directive: Who reports and when.
- SEBI Master Circular for LODR, 30 January 2026, Section IV-B (BRSR, Section A question 26): Atul's own material issues, used for the comparison.

## Note

Independent learning project on public data. Scores and financial sizes are my judgements, labelled as such in `data/assumptions.csv` and the Data_Issues sheet. They are not Atul's views. No client or employer data is used.
