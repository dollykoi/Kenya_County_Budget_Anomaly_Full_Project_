# Data sources and provenance

## Official source reports

The study uses public County Governments Budget Implementation Review Reports published by the Office of the Controller of Budget.

| Period | Publication | Coverage | Counties |
|---|---|---|---:|
| Q1 FY 2025/26 | November 2025 | First quarter | 47 |
| Q2 FY 2025/26 | February 2026 | Cumulative first half | 47 |
| Q3 FY 2025/26 | May 2026 | Cumulative first nine months | 47 |

Q2 and Q3 extend the same financial year. They are not independent annual observations.

The exact download URLs, original filenames, publication labels, and SHA-256 hashes are stored in:

- `source_manifest.csv` for tabular inspection
- `source_manifest.json` for programmatic use
- `../results/analysis_metadata.json` together with model settings

## Acquisition and verification

The full-project notebook downloads the reports from the official OCoB website. It records file size, page count, and SHA-256 values before extraction. Each fresh execution compares the downloaded hashes with the manifest. A changed hash represents a different source file rather than an identical source.

The raw PDFs are not included in this repository because their combined size is approximately 134 MB. They are public records available through the manifest URLs. No login, token, credential, or private data source is required.

## Extraction coverage

County-anchored PDF extraction uses PyMuPDF. Four table groups are recovered from each report:

1. Budget allocation, expenditure, and absorption
2. Own-source revenue
3. Arrears or receivables
4. Expenditure by economic classification

This gives 12 required county tables across the three reports. Every required table contains all 47 counties. The final audit contains 24 checks, all of which passed. Printed monetary totals reconciled within Kshs 0.050 million, consistent with published rounding.

The row-level audit tolerances in `results/extraction_audit.csv` are distinct from the final printed-total reconciliation maximum. They represent separate quality measures.

## Derived observations

The unit of analysis is one county in one reporting period. The final dataset contains 141 county-period observations and eight modelling features:

- `overall_absorption`
- `dev_absorption`
- `rec_absorption`
- `osr_performance`
- `dev_budget_share`
- `personnel_share`
- `arrears_ratio`
- `log_budget`

Features are standardised separately within Q1, Q2, and Q3. The unstandardised values remain available for interpretation.

## County boundaries

The dashboard uses the simplified Kenya ADM1 GeoJSON from geoBoundaries, obtained through the Humanitarian Data Exchange. Geometry is used only for visualisation. Attribution and county-label matching are recorded in `../app/CREDITS.md`.

## Data ethics

Only aggregate public government records are used. The repository contains no private or personally identifiable financial records, human participants, named-official transaction data, credentials, or secrets. Statistical flags support professional review and do not establish wrongdoing.
